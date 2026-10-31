#!/usr/bin/env python3
"""Score every judged TREC-CT (patient, trial) pool pair with the MedCPT cross-encoder (POST HOC M3, P1-2b).

Label-free: reads only the stored pair lists (patient and trial ids) and the texts, never grades.
Input per the model card: [query, article] with query = patient view and article =
"<trial title>. <rest of the trial view>", truncation=True (longest first), max_length 512;
score = the single relevance logit. Work is saved in length-sorted blocks so an interrupted run
resumes (exit 10 after --max-blocks new blocks; a fresh process returns MPS memory on this 8 GB machine).

Writes results/m3_baselines/cache/medcpt_ce_trials/{scores.npy (fp32), pairs.tsv, info.json}.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import EMB, MODELS, TRIALS_GROUPS, TRIALS_IN, lib_versions, model_path, sha256_file, utc, write_json  # noqa: E402
import texts as T  # noqa: E402

MODELS.setdefault("medcpt_ce", ("ncbi/MedCPT-Cross-Encoder", "71caf65d4927987813984f54c284405a13fcca49"))
OUT_DIR = EMB / "medcpt_ce_trials"
BLOCK = 512
MAX_LEN = 512


def log(msg):
    print(f"[{utc()}] {msg}", flush=True)


def free_mps():
    import torch
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()


def article(view: str) -> str:
    title, rest = T.trial_title_rest(view)
    rest = " ".join(x.strip() for x in rest.split("\n") if x.strip())
    return f"{title.rstrip('.')}. {rest}" if rest else title


def all_pairs():
    s = set()
    for g in TRIALS_GROUPS:
        with np.load(TRIALS_IN / "scores" / g / "zeroshot.npz", allow_pickle=False) as z:
            for f in ("validation", "test"):
                s |= set(zip(z[f"{f}_patients"].astype(str).tolist(), z[f"{f}_nct_ids"].astype(str).tolist()))
    return sorted(s)


class CE:
    def __init__(self, device):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        p = model_path("medcpt_ce")
        self.tok = AutoTokenizer.from_pretrained(p)
        self.m = AutoModelForSequenceClassification.from_pretrained(p).to(device).eval()
        self.device, self.torch = device, torch
        self.info = {"max_length": MAX_LEN, "truncation": "longest_first (truncation=True)",
                     "input": "[patient view, trial title + '. ' + rest]", "score": "logits[:, 0]"}

    def __call__(self, pairs, bs=16):
        out = []
        for i in range(0, len(pairs), bs):
            enc = self.tok([list(x) for x in pairs[i:i + bs]], truncation=True, padding=True,
                           max_length=MAX_LEN, return_tensors="pt")
            enc = {k: v.to(self.device) for k, v in enc.items()}
            with self.torch.no_grad():
                lg = self.m(**enc).logits[:, 0]
            out.append(lg.float().cpu().numpy())
            del enc, lg
        free_mps()
        return np.concatenate(out).astype(np.float32)


def device_check(items, n=64):
    import torch
    if not torch.backends.mps.is_available():
        return {"device": "cpu", "reason": "mps unavailable"}
    sub = items[:n]
    a = CE("cpu")(sub)
    b = CE("mps")(sub)
    diff = float(np.abs(a - b).max())
    r = float(np.corrcoef(a, b)[0, 1])
    ok = bool(diff <= 0.05 and r >= 0.9999)
    return {"device": "mps" if ok else "cpu", "n": len(sub), "max_abs_logit_diff": diff, "pearson": r,
            "rule": "max |cpu - mps| <= 0.05 and Pearson >= 0.9999", "pass": ok}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-blocks", type=int, default=None)
    a = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    final = OUT_DIR / "scores.npy"
    if final.exists():
        log("cached")
        return
    tv, rv = T.topic_views(), T.trial_views()
    pairs = all_pairs()
    items = [(tv[p], article(rv[n])) for p, n in pairs]
    parts = OUT_DIR / "_parts"
    parts.mkdir(exist_ok=True)
    dcf = parts / "device_check.json"
    if dcf.exists():
        dc = json.loads(dcf.read_text())
    else:
        # check on the longest pairs (worst case for numerical drift)
        lens0 = np.asarray([len(x[0]) + len(x[1]) for x in items])
        dc = device_check([items[i] for i in np.argsort(-lens0, kind="stable")[:64]])
        write_json(dcf, dc)
        import gc
        gc.collect()
        free_mps()
    log(f"pairs {len(pairs)}; device check {dc}")
    enc = CE(dc["device"])
    lens = np.asarray([len(x[0]) + len(x[1]) for x in items])
    order = np.argsort(lens, kind="stable")
    nb = (len(order) + BLOCK - 1) // BLOCK
    t0, new = time.time(), 0
    for bi in range(nb):
        pf = parts / f"block_{bi:05d}.npy"
        if pf.exists():
            continue
        if a.max_blocks is not None and new >= a.max_blocks:
            log(f"pausing after {new} new blocks")
            sys.exit(10)
        new += 1
        idx = order[bi * BLOCK:(bi + 1) * BLOCK]
        np.save(pf, enc([items[i] for i in idx]))
        log(f"block {bi + 1}/{nb} done, {time.time() - t0:.0f}s this process")
    S = np.zeros(len(items), dtype=np.float32)
    for bi in range(nb):
        S[order[bi * BLOCK:(bi + 1) * BLOCK]] = np.load(parts / f"block_{bi:05d}.npy")
    if not np.isfinite(S).all():
        raise SystemExit("non-finite scores")
    np.save(final, S)
    (OUT_DIR / "pairs.tsv").write_text("".join(f"{p}\t{n}\n" for p, n in pairs), encoding="utf-8")
    write_json(OUT_DIR / "info.json", {"created_utc": utc(), "model": MODELS["medcpt_ce"][0], "revision": MODELS["medcpt_ce"][1],
                                       "n_pairs": len(pairs), "device_check": dc, "encoder": enc.info, "block": BLOCK,
                                       "libs": lib_versions(), "scores_sha256": sha256_file(final),
                                       "pairs_sha256": sha256_file(OUT_DIR / "pairs.tsv")})
    for pf in list(parts.glob("*.npy")) + list(parts.glob("*.json")):
        pf.unlink()
    parts.rmdir()
    log("done")


if __name__ == "__main__":
    main()
