#!/usr/bin/env python3
"""Fresh MPNet encodes used only by the gates (G1) and the integrity check (G4).

Why: the stored per-checkpoint numbers (eval_validation2021, eval_test, test2022_summary) came from
run_phase1_embedding_evaluation.py, which encodes every text afresh with SentenceTransformer at its
default max_seq_length (384). The paper's scoring path reads the frozen text cache, whose vectors
were encoded with max_seq_length 512 (texts longer than 384 tokens differ). To reproduce a stored
number exactly, its own embedding source is rebuilt here. Test scoring for the study itself keeps
the paper's path. Writes embeddings only; no metric is computed.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import INPUTS, ROOT, env_ok, sha256_file, utc, write_json  # noqa: E402

FILES = {"trials_validation": "preprocess/trec_ct_splits/validation.jsonl",
         "trials_test": "preprocess/trec_ct_splits/test.jsonl",
         "go_test": "preprocess/go_ppi_splits/test.jsonl"}
DIR = INPUTS / "fresh_mpnet"


def texts_of(path):
    sys.path.insert(0, str(ROOT))
    import json
    from run_phase1_embedding_evaluation import content_to_text
    recs = [json.loads(x) for x in open(ROOT / path, encoding="utf-8") if x.strip()]
    ta = [content_to_text(r["resume"], "resume") for r in recs]
    tb = [content_to_text(r["job"], "job") for r in recs]
    lab = {"good_fit": 2, "potential_fit": 1, "no_fit": 0}
    grades = [int(r["job"]["grade"]) if r["job"].get("grade") is not None
              else lab[(r.get("metadata") or {})["original_label"]] for r in recs]
    return recs, ta, tb, grades


def load(name, device):
    """-> dict(base, left_index, right_index, grades, embedding_dim) built from the fresh encode."""
    _, ta, tb, grades = texts_of(FILES[name])
    z = np.load(DIR / f"{name}_{device}.npz", allow_pickle=False)
    pos = {str(k): i for i, k in enumerate(z["keys"])}
    h = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()  # noqa: E731
    return {"base": z["embeddings"].astype(np.float32), "embedding_dim": 768,
            "left_index": np.asarray([pos[h(t)] for t in ta]), "right_index": np.asarray([pos[h(t)] for t in tb]),
            "grades": np.asarray(grades)}


def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, choices=list(FILES))
    ap.add_argument("--device", required=True, choices=["cpu", "mps"])
    args = ap.parse_args()
    from huggingface_hub import snapshot_download
    from sentence_transformers import SentenceTransformer
    _, ta, tb, _ = texts_of(FILES[args.name])
    uniq = list(dict.fromkeys(ta + tb))
    snap = snapshot_download("sentence-transformers/all-mpnet-base-v2", local_files_only=True)
    enc = SentenceTransformer(snap, device=args.device)
    t0 = time.time()
    parts = []
    for i in range(0, len(uniq), 2000):        # chunks keep MPS memory bounded; progress is logged
        parts.append(enc.encode(uniq[i:i + 2000], batch_size=32, convert_to_numpy=True, show_progress_bar=False))
        if args.device == "mps":
            import torch
            torch.mps.empty_cache()
        print(f"  {min(i + 2000, len(uniq))}/{len(uniq)} ({time.time() - t0:.0f}s)", flush=True)
    E = np.concatenate(parts)
    keys = np.asarray([hashlib.sha256(t.encode("utf-8")).hexdigest() for t in uniq])
    DIR.mkdir(parents=True, exist_ok=True)
    np.savez(DIR / f"{args.name}_{args.device}.npz", keys=keys, embeddings=E.astype(np.float32))
    write_json(DIR / f"{args.name}_{args.device}.json",
               {"file": FILES[args.name], "file_sha256": sha256_file(ROOT / FILES[args.name]), "n_texts": len(uniq),
                "device": args.device, "max_seq_length": enc.max_seq_length, "snapshot": Path(snap).name,
                "seconds": round(time.time() - t0, 1), "utc": utc()})
    print(f"{args.name} {args.device}: {len(uniq)} texts, max_seq_length {enc.max_seq_length}, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
