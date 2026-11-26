"""Camera-ready reviewer request (R1): trial fusion with the full weight grid {0, 0.1, ..., 1.0}.

POST HOC, reviewer-requested sensitivity; not preregistered; descriptive.

Reuses the confirmatory per-pair score arrays unchanged (text score, hierarchy / exact /
shuffled phi, grades) and the confirmatory analysis code unchanged
(scripts/trials_fusion_confirm/{analyze,score}.py, trials_domain/fusion_confirm.py).
Only the weight grid differs. The pinned grid {0, ..., 0.5} is run first on the same arrays
and must reproduce the confirmatory analysis exactly; otherwise the run aborts.

Usage:
    PYTHONHASHSEED=0 .venv/bin/python scripts/additional_experiments/trials_full_grid.py \
        --scores results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
        --pins results/m3_baselines/_inputs/trials/pins_r2.json \
        --confirmatory results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
        --out results/additional_experiments/trials_full_grid
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trials_domain import fusion_confirm as fc  # noqa: E402

LABEL = "POST HOC: reviewer-requested full weight grid sensitivity; not preregistered; descriptive"
FULL_GRID = [i / 10 for i in range(11)]
METRICS_OUT = ("pooled", "hard", "g1g0", "ap", "ndcg10")


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


an = _load("scripts/trials_fusion_confirm/analyze.py", "an_tr")
score = _load("scripts/trials_fusion_confirm/score.py", "score_tr")


def reselect(src: Path, dst: Path, grid) -> dict:
    """Copy one score group and rewrite selected_w.json with weights selected on ``grid``."""
    dst.mkdir(parents=True, exist_ok=True)
    sel = json.loads((src / "selected_w.json").read_text())
    counts = {}
    for name, rec in sel["models"].items():
        npz = src / f"{name}.npz"
        shutil.copy2(npz, dst / npz.name)
        with np.load(npz, allow_pickle=False) as z:
            d = {k: z[k] for k in z.files}
        prep = {"grades": d["validation_grades"], "queries": d["validation_patients"]}
        for v in rec["variants"]:
            rec["variants"][v] = score.selection_record(d["validation_text"], d[f"validation_phi_{v}"], prep, grid)
        counts[name] = rec["variants"]["hierarchy"]["global_z"]["w"]
    (dst / "selected_w.json").write_text(json.dumps(fc.json_safe(sel), indent=2) + "\n")
    return counts


def run(scores: Path, pins: dict, grid, work: Path) -> dict:
    groups = ["2022/all"] + [f"2021/fold_{k}" for k in range(5)]
    weights = {g: reselect(scores / g, work / g, grid) for g in groups}
    a = pins["analysis"]
    B = a["B"]
    res = {"grid": grid, "selected_w_hierarchy_global_z": weights, "cohorts": {}}
    c22 = an.assemble_2022(work, grid)
    res["cohorts"]["2022"] = an.cohort_analysis(
        "2022", an.D_2022(c22, c22["trained"]), an.D_2022(c22, ["zeroshot"]), c22["patients"], c22["patients"],
        {"trained": c22["trained"]}, pins, B, c22["condition_signal"], fractions=c22["fractions"])
    cv = pins["cohort2021"]
    c21 = an.assemble_2021(work, grid, cv["seeds"], cv["n_folds"])
    res["cohorts"]["2021"] = an.cohort_analysis(
        "2021", c21["D_trained"], c21["D_zeroshot"], c21["trained_patients"], c21["zeroshot_patients"],
        {"trained": c21["trained"]}, pins, B, c21["condition_signal"])
    return an.strip(res)


def table(res: dict) -> dict:
    out = {}
    for y, c in res["cohorts"].items():
        for kind in ("trained", "zeroshot"):
            blk = c[kind]["primary"]
            out[f"{y}/{kind}"] = {m: {k: blk[m][k] for k in ("point", "ci95")} for m in METRICS_OUT if m in blk}
    return out


def main() -> int:
    fc.require_hashseed()
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", type=Path, required=True)
    ap.add_argument("--pins", type=Path, required=True)
    ap.add_argument("--confirmatory", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; refusing to overwrite")
    pins = json.loads(args.pins.read_text())
    pinned_grid = pins["analysis"]["weight_grid"]
    work = args.out / "_work"

    t0 = time.time()
    repro = run(args.scores, pins, pinned_grid, work / "pinned_grid")
    conf = json.loads(args.confirmatory.read_text())
    check = {}
    for y in ("2022", "2021"):
        for kind in ("trained", "zeroshot"):
            for m in METRICS_OUT:
                mine = repro["cohorts"][y][kind]["primary"].get(m, {}).get("point")
                ref = conf["cohorts"][y][kind]["primary"].get(m, {}).get("point")
                if mine is None or ref is None:
                    continue
                check[f"{y}/{kind}/{m}"] = {"rerun": mine, "confirmatory": ref, "equal": abs(mine - ref) < 1e-12}
    if not all(v["equal"] for v in check.values()):
        bad = {k: v for k, v in check.items() if not v["equal"]}
        raise SystemExit(f"pinned-grid rerun does not reproduce the confirmatory analysis: {bad}")

    full = run(args.scores, pins, FULL_GRID, work / "full_grid")
    shutil.rmtree(work)

    def n_above(res):
        ws = [w for g in res["selected_w_hierarchy_global_z"].values() for n, w in g.items()]
        return {"n_models": len(ws), "n_w_above_0.5": sum(w > 0.5 for w in ws), "max_w": max(ws),
                "n_w_zero": sum(w == 0 for w in ws)}

    out = {"label": LABEL, "post_hoc": True, "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "seconds": round(time.time() - t0, 1),
           "inputs": {"scores": str(args.scores), "pins": str(args.pins),
                      "confirmatory_analysis": str(args.confirmatory)},
           "reproduction_check": {"all_equal": True, "n": len(check), "items": check},
           "pinned_grid": {"grid": pinned_grid, "weights": n_above(repro), "primary": table(repro)},
           "full_grid": {"grid": FULL_GRID, "weights": n_above(full), "primary": table(full),
                         "selected_w_hierarchy_global_z": full["selected_w_hierarchy_global_z"]}}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "analysis.json").write_text(json.dumps(fc.json_safe(out), indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("pinned_grid", "full_grid")}, indent=1, default=str)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
