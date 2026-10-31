#!/usr/bin/env python3
"""Score the 65 GO-decomposition protein heads on the unmasked published-split validation and test
files (A-pub path: published_prepared + fc.text_scores, CPU) and on HuRI (per-protein embedding
lookup, gated by G2b), and freeze every fusion weight on the published validation file only
(fc.fit_arm for AZ-X, AZ-S, GZ-P). Writes score trees in the layout of
scripts/go_ppi_fusion_confirm/score.py and the validation-only secondary-arm choice. No test
metric is computed here.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (GO_ARMS, GO_STORED_A, GO_STORED_HURI, INPUTS, OUT, POST_HOC_LABEL, PROT_ARMS, SEEDS,  # noqa: E402
                    ckpt_path, env_ok, read_json, require_gate, sha256_arr, sha256_file, utc, write_json)
import prot_lib as PL  # noqa: E402


def tree(arm: str, cohort: str) -> Path:
    g = "A/all" if cohort == "published" else "huri/all"
    return OUT / f"proteins_{arm}_{cohort}" / "scores" / g


def link(dst: Path, src: Path):
    if not dst.exists():
        dst.symlink_to(src)


def main():
    env_ok()
    gate = require_gate()
    t0 = time.time()
    fc = PL.fc
    pins = PL.pins()
    pp = PL.Prepared(pins)
    stA = read_json(GO_STORED_A / "selected_w.json")
    stH = read_json(GO_STORED_HURI / "selected_w.json")
    with np.load(GO_STORED_HURI / "phis_test.npz", allow_pickle=False) as z:
        h_anchors, h_partners = z["anchors"].astype(str), z["partners"].astype(str)
    vecs = pp.protein_vectors("test")
    if not read_json(OUT / "_gate" / "gate.json")["gates"]["G2b"]["passed"]:
        raise SystemExit("G2b not passed: HuRI lookup path not allowed")
    info = {"post_hoc": True, "label": POST_HOC_LABEL, "started_utc": utc(), "gate_passed": gate["passed"],
            "embedding_sources": {f: pp.files[f]["embedding_sources"] for f in pp.files},
            "files": {f: {"path": pp.files[f]["path"], "sha256": pp.files[f]["sha256"]} for f in pp.files}, "arms": {}}
    with np.load(GO_STORED_A / "phis_validation.npz", allow_pickle=False) as z:
        vphi = {k[4:]: z[k] for k in z.files if k.startswith("phi_")}
        vgr = z["grades"]
        ai_v = fc.AnchorIndex(z["anchors"].astype(object), vgr)   # as an.Group builds it
    val_text_level = {}
    for arm in PROT_ARMS:
        gd, gh = tree(arm, "published"), tree(arm, "huri")
        if (gd / "selected_w.json").exists() or (gh / "selected_w.json").exists():
            raise SystemExit(f"{gd} exists; scores are written once")
        gd.mkdir(parents=True)
        gh.mkdir(parents=True)
        for f in ("validation", "test"):
            link(gd / f"phis_{f}.npz", GO_STORED_A / f"phis_{f}.npz")
        link(gh / "phis_test.npz", GO_STORED_HURI / "phis_test.npz")
        models, hmodels, lv = {}, {}, []
        for s in SEEDS:
            name = f"f100_s{s}"
            vt, tt = pp.text("validation", arm, s), pp.text("test", arm, s)
            ht = PL.lookup_scores(vecs, list(h_anchors), list(h_partners), arm, s, pp.ctx.config)
            for t in (vt, tt, ht):
                if not np.isfinite(t).all():
                    raise SystemExit(f"non-finite scores {arm} s{s}")
            np.savez(gd / f"{name}.npz", validation_text=vt, test_text=tt)
            np.savez(gh / f"{name}.npz", test_text=ht)
            v = {"text": vt, "phi": vphi, "grades": vgr, "queries": ai_v.queries, "ai": ai_v}
            ck = ckpt_path("proteins", arm, s)
            rec = {"kind": "random_window" if arm == "randwin" else "ontology_guided", "arm": arm, "checkpoint": str(ck),
                   "sha256": sha256_file(ck), "fraction": 100, "seed": s,
                   "text_sha256": {"validation": sha256_arr(vt), "test": sha256_arr(tt), "huri_test": sha256_arr(ht)},
                   "arms": {a: fc.fit_arm(a, v) for a in PL.ARMS}}
            models[name] = rec
            hmodels[name] = {k: rec[k] for k in ("kind", "arm", "checkpoint", "sha256", "fraction", "seed")}
            lv.append(float(np.nanmean(fc.anchor_metrics(vt, ai_v)["pooled"])))
        write_json(gd / "selected_w.json", fc.json_safe({"files": stA["files"], "models": models, "post_hoc": True,
                                                          "label": POST_HOC_LABEL, "frozen_utc": utc()}))
        write_json(gh / "selected_w.json", fc.json_safe({"files": {"test": stH["files"]["test"]}, "models": hmodels,
                                                          "post_hoc": True, "label": POST_HOC_LABEL,
                                                          "note": "weights come from the published validation file "
                                                                  "(proteins_<arm>_published), as the paper's HuRI cohort"}))
        val_text_level[arm] = {"per_seed": lv, "mean": float(np.mean(lv))}
        info["arms"][arm] = {n: {a: m["arms"][a]["w"] for a in PL.ARMS} for n, m in models.items()}
        print(f"{arm}: w(AZ-X) {[m['arms']['AZ-X']['w'] for m in models.values()]} val text pooled "
              f"{val_text_level[arm]['mean']:.4f} ({time.time() - t0:.0f}s)", flush=True)
    best = max(GO_ARMS, key=lambda a: (val_text_level[a]["mean"], -GO_ARMS.index(a)))
    write_json(INPUTS / "go_arm_selection.json",
               {"rule": "GO arm with the highest mean (over 5 seeds) validation macro pooled AUC of the text score "
                        "(fc.anchor_metrics on the published validation file); ties -> earlier arm in the fixed order",
                "selected": best, "validation_text_pooled": val_text_level, "utc": utc(), "uses_test": False})
    info["go_arm_selected_on_validation"] = best
    info["huri_pairs"] = int(len(h_anchors))
    info["seconds"] = round(time.time() - t0, 1)
    info["finished_utc"] = utc()
    write_json(INPUTS / "score_proteins_info.json", info)
    print(f"proteins scored in {info['seconds']}s; validation-selected GO arm {best}")


if __name__ == "__main__":
    main()
