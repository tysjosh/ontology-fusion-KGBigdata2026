#!/usr/bin/env python3
"""Score the 35 MeSH-decomposition trial heads on the paper's TREC-CT 2022 validation and test files
(paper path: frozen text cache + published chunks, epf.text_scores, CPU) and freeze every fusion
weight on validation only (score.selection_record). Writes one score tree per arm in the layout of
scripts/trials_fusion_confirm/score.py, plus the paper-f100 reference tree. No test metric is
computed here.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (OUT, POST_HOC_LABEL, SEEDS, TRIALS_ARMS, TRIALS_STORED, TRIALS_TRAINED_TREE, ckpt_path,  # noqa: E402
                    env_ok, read_json, require_gate, sha256_arr, sha256_file, utc, write_json)
import trials_lib as TL  # noqa: E402


def tree(arm: str) -> Path:
    return OUT / f"trials_{arm}_trec2022" / "scores" / "2022" / "all"


def main():
    env_ok()
    require_gate()
    t0 = time.time()
    fc, score = TL.fc, TL.score
    pins = TL.pins()
    grid = pins["analysis"]["weight_grid"]
    base = TL.stored_zeroshot()
    sel0 = read_json(TRIALS_STORED / "selected_w.json")
    prep = TL.prepared(pins)
    for f in ("validation", "test"):
        p = prep[f]
        same = (np.array_equal(np.asarray(p["queries"]).astype(str), base[f"{f}_patients"].astype(str)) and
                np.array_equal(np.asarray(p["nct_ids"]).astype(str), base[f"{f}_nct_ids"].astype(str)) and
                np.array_equal(np.asarray(p["grades"]), base[f"{f}_grades"]))
        if not same:
            raise SystemExit(f"prepared {f} pair order differs from the stored arrays")
    info = {"post_hoc": True, "label": POST_HOC_LABEL, "started_utc": utc(), "weight_grid": grid,
            "embedding_sources": {f: prep[f]["embedding_sources"] for f in prep},
            "files": {f: {"path": prep[f]["path"], "sha256": prep[f]["sha256"]} for f in prep}, "arms": {}}
    for arm in TRIALS_ARMS:
        gd = tree(arm)
        if (gd / "selected_w.json").exists():
            raise SystemExit(f"{gd} exists; scores are written once")
        gd.mkdir(parents=True)
        models = {}
        for s in SEEDS:
            d = dict(base)
            for f in ("validation", "test"):
                t = TL.text(prep[f], arm, s)
                if t.shape != base[f"{f}_text"].shape or not np.isfinite(t).all():
                    raise SystemExit(f"bad scores {arm} s{s} {f}")
                d[f"{f}_text"] = t
            name = f"f100_s{s}"
            np.savez(gd / f"{name}.npz", **d)
            ck = ckpt_path("trials", arm, s)
            models[name] = {"kind": "random_window" if arm == "randwin" else "ontology_guided", "arm": arm,
                            "checkpoint": str(ck), "sha256": sha256_file(ck), "fraction": 100, "seed": s,
                            "text_sha256": {f: sha256_arr(d[f"{f}_text"]) for f in ("validation", "test")},
                            "variants": {v: score.selection_record(d["validation_text"], d[f"validation_phi_{v}"],
                                                                   {"grades": d["validation_grades"],
                                                                    "queries": d["validation_patients"]}, grid)
                                         for v in TL.VARIANTS}}
        out = {k: v for k, v in sel0.items() if k != "models"}
        out.update({"models": models, "post_hoc": True, "label": POST_HOC_LABEL, "frozen_utc": utc()})
        write_json(gd / "selected_w.json", fc.json_safe(out))
        info["arms"][arm] = {n: {"w_hierarchy_global_z": m["variants"]["hierarchy"]["global_z"]["w"]} for n, m in models.items()}
        print(f"{arm}: w(hier) {[m['variants']['hierarchy']['global_z']['w'] for m in models.values()]} "
              f"({time.time() - t0:.0f}s)", flush=True)
    # reference tree: the paper's 2022 trained f100 models (stored arrays, stored selections)
    ref = OUT / "trials_paperf100_trec2022" / "scores" / "2022" / "all"
    ref.mkdir(parents=True, exist_ok=True)
    selR = read_json(TRIALS_TRAINED_TREE / "2022" / "all" / "selected_w.json")
    keep = [f"f100_s{s}" for s in SEEDS]
    for n in keep:
        shutil.copy2(TRIALS_TRAINED_TREE / "2022" / "all" / f"{n}.npz", ref / f"{n}.npz")
    outR = {k: v for k, v in selR.items() if k != "models"}
    outR["models"] = {n: selR["models"][n] for n in keep}
    outR.update({"post_hoc": True, "label": POST_HOC_LABEL,
                 "note": "copied from the paper's stored 2022 score export (5 f100 models); reference only"})
    write_json(ref / "selected_w.json", fc.json_safe(outR))
    info["reference_tree"] = {"source": str(TRIALS_TRAINED_TREE / "2022" / "all"),
                              "npz_sha256": {n: sha256_file(ref / f"{n}.npz") for n in keep}}
    info["seconds"] = round(time.time() - t0, 1)
    info["finished_utc"] = utc()
    write_json(OUT / "_inputs" / "score_trials_info.json", info)
    print(f"trials scored in {info['seconds']}s")


if __name__ == "__main__":
    main()
