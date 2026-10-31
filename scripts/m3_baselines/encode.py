#!/usr/bin/env python3
"""Encode texts or sequences with a pinned zero-shot encoder (POST HOC M3 baselines).

Label-free: reads only texts / sequences, never grades. Writes
results/m3_baselines/cache/<slug>/{embeddings.npy (fp32), keys.txt, info.json}; work is saved in
blocks so an interrupted run resumes.

  --model spubmedbert --domain trials|goppi      SentenceTransformer, default max_seq_length, mean pooling
  --model medcpt      --domain trials            query encoder (patients) + article encoder (trials), [CLS]
  --model medcpt      --domain goppi             article encoder for both sides, [CLS]
  --model esm2_150m|esm2_35m --domain goppi      EsmModel, mean of last layer over residues
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import EMB, MODELS, ROOT, lib_versions, model_path, sha256_file, utc, write_json  # noqa: E402
import texts as T  # noqa: E402

BLOCK = 1024
MAX_NEW_BLOCKS = None     # --max-blocks: exit (code 10) after this many new blocks; a fresh process
                          # then resumes, which returns all MPS memory (it grows on this 8 GB machine)


def free_mps():
    """Release cached MPS memory (8 GB machine: the cache otherwise grows into swap)."""
    import torch
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()


def device_name(force_cpu=False):
    import torch
    return "mps" if (torch.backends.mps.is_available() and not force_cpu) else "cpu"


# --------------------------------------------------------------------------- encoders
class STEncoder:
    def __init__(self, key, device):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(model_path(key), device=device)
        self.m.eval()
        self.info = {"max_seq_length": int(self.m.max_seq_length), "pooling": "sentence-transformers modules (mean)",
                     "normalised": False}

    def __call__(self, items, bs=32):
        return np.asarray(self.m.encode(list(items), batch_size=bs, convert_to_numpy=True,
                                        show_progress_bar=False), dtype=np.float32)


class HFCLSEncoder:
    """MedCPT query / article encoder: last_hidden_state[:, 0] (MedCPT model card)."""

    def __init__(self, key, device, max_length=512, pairs=False):
        import torch
        from transformers import AutoModel, AutoTokenizer
        p = model_path(key)
        self.tok = AutoTokenizer.from_pretrained(p)
        self.m = AutoModel.from_pretrained(p).to(device).eval()
        self.device, self.max_length, self.pairs, self.torch = device, max_length, pairs, torch
        self.info = {"max_length": max_length, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair" if pairs else "text"}

    def __call__(self, items, bs=16):
        out = []
        for i in range(0, len(items), bs):
            chunk = items[i:i + bs]
            enc = self.tok([list(x) for x in chunk] if self.pairs else list(chunk), truncation=True, padding=True,
                           max_length=self.max_length, return_tensors="pt")
            enc = {k: v.to(self.device) for k, v in enc.items()}
            with self.torch.no_grad():
                h = self.m(**enc).last_hidden_state[:, 0, :]
            out.append(h.float().cpu().numpy())
            del enc, h
            free_mps()
        return np.concatenate(out).astype(np.float32)


class ESMEncoder:
    def __init__(self, key, device, budget=8192):
        sys.path.insert(0, str(ROOT))
        from transformers import EsmModel, EsmTokenizer
        p = model_path(key)
        self.tok = EsmTokenizer.from_pretrained(p)
        self.m = EsmModel.from_pretrained(p).to(device).eval()
        self.device, self.budget = device, budget
        self.info = {"max_residues": 1022, "pooling": "mean of last hidden layer over residues (BOS/EOS/pad excluded)",
                     "token_budget": budget}

    def __call__(self, seqs, bs=None):
        from go_function import features as F
        out = np.zeros((len(seqs), self.m.config.hidden_size), dtype=np.float32)
        for b in F.length_batches([len(s) for s in seqs], self.budget):
            out[b] = F.embed_batch(self.m, self.tok, [seqs[i] for i in b], self.device)
            free_mps()
        return out


def make(model, side, device):
    if model == "spubmedbert":
        return STEncoder("spubmedbert", device)
    if model == "medcpt":
        if side == "query":
            return HFCLSEncoder("medcpt_query", device, 512, pairs=False)
        return HFCLSEncoder("medcpt_article", device, 512, pairs=True)
    if model.startswith("esm2"):
        return ESMEncoder(model, device)
    raise SystemExit(model)


# --------------------------------------------------------------------------- inputs
def sides(model, domain):
    """[(side_name, keys, items, encoder_side)]"""
    if domain == "trials":
        tv, rv = T.topic_views(), T.trial_views()
        tk, tt = T.ordered(tv)
        rk, rt = T.ordered(rv)
        if model == "medcpt":
            return [("topics", tk, tt, "query"), ("trials", rk, [T.trial_title_rest(x) for x in rt], "article")]
        return [("topics", tk, tt, "doc"), ("trials", rk, rt, "doc")]
    if model.startswith("esm2"):
        seqs, _ = T.protein_sequences()
        pv = T.protein_views()
        missing = [p for p in pv if p not in seqs]
        if missing:
            raise SystemExit(f"{len(missing)} proteins have no STRING sequence, e.g. {missing[:5]}")
        keys = sorted(pv)
        return [("proteins", keys, [seqs[k][:1022] for k in keys], "seq")]
    pv = T.protein_views()
    keys, views = T.ordered(pv)
    if model == "medcpt":
        return [("proteins", keys, [T.protein_title_rest(v) for v in views], "article")]
    return [("proteins", keys, views, "doc")]


def device_check(model, side, items, n=64):
    """CPU vs MPS on the first n items: per-item cosine must be >= 0.999."""
    import torch
    if not torch.backends.mps.is_available():
        return {"device": "cpu", "reason": "mps unavailable"}
    sub = items[:n]
    a = make(model, side, "cpu")(sub)
    b = make(model, side, "mps")(sub)
    cos = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
    ok = bool(cos.min() >= 0.999)
    return {"device": "mps" if ok else "cpu", "n": len(sub), "min_cosine": float(cos.min()), "pass": ok}


def encode_side(model, domain, name, keys, items, side, out_dir: Path, log):
    d = out_dir / name
    d.mkdir(parents=True, exist_ok=True)
    final = d / "embeddings.npy"
    if final.exists():
        log(f"{name}: cached")
        return json.loads((d / "info.json").read_text())
    parts = d / "_parts"
    parts.mkdir(exist_ok=True)
    dcf = parts / "device_check.json"
    if dcf.exists():          # resumed run: the check was made before the first block
        dc = json.loads(dcf.read_text())
    else:
        dc = device_check(model, side, items)
        write_json(dcf, dc)
        import gc
        gc.collect()
        free_mps()
    log(f"{name}: device check {dc}")
    enc = make(model, side, dc["device"])
    # length-sorted blocks for speed; stored in original key order
    lens = np.asarray([len(x) if isinstance(x, str) else len(x[0]) + len(x[1]) for x in items])
    order = np.argsort(lens, kind="stable")
    t0 = time.time()
    nb = (len(order) + BLOCK - 1) // BLOCK
    new_blocks = 0
    for bi in range(nb):
        pf = parts / f"block_{bi:05d}.npy"
        if pf.exists():
            continue
        if MAX_NEW_BLOCKS is not None and new_blocks >= MAX_NEW_BLOCKS:
            log(f"{name}: pausing after {new_blocks} new blocks (restart to resume)")
            sys.exit(10)
        new_blocks += 1
        idx = order[bi * BLOCK:(bi + 1) * BLOCK]
        vec = enc([items[i] for i in idx])
        np.save(pf, vec)
        free_mps()
        el = time.time() - t0
        log(f"{name}: block {bi + 1}/{nb} done, {el:.0f}s elapsed")
    dim = np.load(parts / "block_00000.npy").shape[1]
    E = np.zeros((len(items), dim), dtype=np.float32)
    for bi in range(nb):
        E[order[bi * BLOCK:(bi + 1) * BLOCK]] = np.load(parts / f"block_{bi:05d}.npy")
    if not np.isfinite(E).all():
        raise SystemExit(f"{name}: non-finite embeddings")
    np.save(final, E)
    (d / "keys.txt").write_text("\n".join(keys) + "\n", encoding="utf-8")
    for pf in list(parts.glob("*.npy")) + list(parts.glob("*.json")):
        pf.unlink()
    parts.rmdir()
    key = {"spubmedbert": "spubmedbert", "esm2_150m": "esm2_150m", "esm2_35m": "esm2_35m"}.get(
        model, "medcpt_query" if side == "query" else "medcpt_article")
    info = {"created_utc": utc(), "model": MODELS[key][0], "revision": MODELS[key][1], "side": side,
            "n": len(items), "dim": int(dim), "device_check": dc, "encoder": enc.info,
            "seconds": round(time.time() - t0, 1), "libs": lib_versions(),
            "embeddings_sha256": sha256_file(final)}
    if model.startswith("esm2"):
        info["truncation"] = "sequences cut to 1,022 residues; count in ../timing.json"
    write_json(d / "info.json", info)
    return info


def esm_timing(model, out_dir: Path, log, limit_h=2.0):
    """f.2 items 6 and 8: coverage, truncation count and MPS time for 200 length-stratified
    sequences, extrapolated to all proteins by residue count. Exit 3 if > limit_h."""
    seqs, _ = T.protein_sequences()
    pv = T.protein_views()
    keys = sorted(pv)
    found = [k for k in keys if k in seqs]
    full = [seqs[k] for k in found]
    trunc = [s[:1022] for s in full]
    order = np.argsort([len(s) for s in trunc], kind="stable")
    pick = order[np.linspace(0, len(order) - 1, 200).round().astype(int)]
    sample = [trunc[i] for i in pick]
    enc = make(model, "seq", device_name())
    enc(sample[:8])  # warm-up
    t0 = time.time()
    enc(sample)
    dt = time.time() - t0
    total_res = sum(len(s) for s in trunc)
    proj = dt * total_res / sum(len(s) for s in sample)
    rec = {"model": MODELS[model][0], "revision": MODELS[model][1], "proteins": len(keys), "sequences_found": len(found),
           "n_truncated_1022": int(sum(1 for s in full if len(s) > 1022)), "sample_seconds": round(dt, 1),
           "projected_hours": round(proj / 3600, 2), "limit_hours": limit_h, "pass": proj / 3600 <= limit_h,
           "device": device_name()}
    write_json(out_dir / "timing.json", rec)
    log(f"ESM timing: {rec}")
    if len(found) != len(keys):
        raise SystemExit(f"ESM coverage {len(found)}/{len(keys)}")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=["spubmedbert", "medcpt", "esm2_150m", "esm2_35m"])
    ap.add_argument("--domain", required=True, choices=["trials", "goppi"])
    ap.add_argument("--timing-only", action="store_true", help="ESM-2: timing gate only")
    ap.add_argument("--max-blocks", type=int, default=None)
    a = ap.parse_args()
    global MAX_NEW_BLOCKS
    MAX_NEW_BLOCKS = a.max_blocks
    out_dir = EMB / f"{a.model}_{a.domain}"
    out_dir.mkdir(parents=True, exist_ok=True)

    def log(msg):
        print(f"[{utc()}] {msg}", flush=True)

    if a.model.startswith("esm2"):
        tf = out_dir / "timing.json"
        rec = json.loads(tf.read_text()) if (tf.exists() and not a.timing_only) else esm_timing(a.model, out_dir, log)
        if a.timing_only:
            sys.exit(0 if rec["pass"] else 3)

    for name, keys, items, side in sides(a.model, a.domain):
        encode_side(a.model, a.domain, name, keys, items, side, out_dir, log)
    log("done")


if __name__ == "__main__":
    main()
