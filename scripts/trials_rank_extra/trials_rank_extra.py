#!/usr/bin/env python3
"""Post hoc MRR and Recall@10 for the confirmed TREC-CT fusion run (no retraining, no rescoring).

Reads the per-pair score export inside the confirmed tarball (extracted to --scores), applies
the confirmatory analysis code unchanged, with two extra per-patient metrics taken from the
same per-query ranking rows (reciprocal_rank, recall@10). The bootstrap draws are the same
common random numbers as the confirmatory analysis (same seed, same draw order), so the six
confirmatory metrics must reproduce analysis.json exactly; the script checks that first.
Writes results/trials_rank_extra/trials_rank_extra.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "trials_fusion_confirm"))
from trials_domain import fusion_confirm as fc  # noqa: E402
import analyze as an  # noqa: E402

SCORES = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/trials_tar/x/results/trials_fusion_confirm/scores")
RUN = SCORES.parent
OUT = ROOT / "results/trials_rank_extra/trials_rank_extra.json"

_orig = fc.per_patient_metrics
EXTRA = ("rr", "r10")


def ppm(scores, grades, queries, patients):
    out = _orig(scores, grades, queries, patients)
    E = fc.epf()
    rows = {r["query"]: r for r in E.ranking_metrics(np.asarray(scores, float), np.asarray(grades),
                                                      np.asarray(queries).astype(str))["per_query"]}
    for k in EXTRA:
        out[k] = np.full(len(patients), np.nan)
    for i, p in enumerate(patients):
        r = rows.get(p)
        if r is not None:
            out["rr"][i] = r["reciprocal_rank"]
            out["r10"][i] = r["recall@10"]
    return out


fc.per_patient_metrics = ppm
fc.METRICS = tuple(fc.METRICS) + EXTRA

LEVELS: dict = {}


def levels_for(gkey, d, sel, patients):
    """Primary condition (hierarchy, global z, validation-selected w): text and fused per patient."""
    vt, tt = d["validation_text"], d["test_text"]
    vp, tp = d["validation_phi_hierarchy"], d["test_phi_hierarchy"]
    ts, ps = fc.zstats(vt), fc.zstats(vp)
    ttz, tpz = fc.zapply(tt, ts), fc.zapply(tp, ps)
    w = sel["variants"]["hierarchy"]["global_z"]["w"]
    tg, tq = d["test_grades"], d["test_patients"]
    return ppm(ttz, tg, tq, patients), ppm(fc.fuse(ttz, tpz, w), tg, tq, patients)


def main():
    pins = json.loads((RUN / "pins_r2.json").read_text())
    a = pins["analysis"]
    B, grid = a["B"], a["weight_grid"]
    ref = json.loads((RUN / "analysis.json").read_text())
    res = {}
    # cohort 2022
    c22 = an.assemble_2022(SCORES, grid)
    r22 = an.cohort_analysis("2022", an.D_2022(c22, c22["trained"]), an.D_2022(c22, ["zeroshot"]),
                             c22["patients"], c22["patients"], {}, pins, B, c22["condition_signal"],
                             fractions=c22["fractions"])
    sel, data = an.load_group(SCORES / "2022" / "all")
    lv22 = {n: levels_for("2022", data[n], sel["models"][n], c22["patients"]) for n in sel["models"]}
    # cohort 2021
    cv = pins["cohort2021"]
    c21 = an.assemble_2021(SCORES, grid, cv["seeds"], cv["n_folds"])
    r21 = an.cohort_analysis("2021", c21["D_trained"], c21["D_zeroshot"], c21["trained_patients"],
                             c21["zeroshot_patients"], {}, pins, B, c21["condition_signal"])
    # 2021 levels: each patient from its own fold
    lv21 = {}
    for k in range(cv["n_folds"]):
        g = SCORES / "2021" / f"fold_{k}"
        s, dd = an.load_group(g)
        pats = fc.sort_topics(set(next(iter(dd.values()))["test_patients"]))
        for n in s["models"]:
            t, f = levels_for("2021", dd[n], s["models"][n], pats)
            lv21.setdefault(n, []).append((pats, t, f))

    def lvl22(names, m):
        T = np.stack([lv22[n][0][m] for n in names]); F = np.stack([lv22[n][1][m] for n in names])
        return fc.point_stat(T), fc.point_stat(F)

    def lvl21(names, patients, m):
        pos = {p: i for i, p in enumerate(patients)}
        T = np.full((len(names), len(patients)), np.nan); F = T.copy()
        for j, n in enumerate(names):
            for pats, t, f in lv21[n]:
                for i, p in enumerate(pats):
                    T[j, pos[p]] = t[m][i]; F[j, pos[p]] = f[m][i]
        return fc.point_stat(T), fc.point_stat(F)

    # reproduction check of the six confirmatory metrics
    worst = 0.0
    checked = 0
    for coh, r in (("2022", r22), ("2021", r21)):
        for enc in ("trained", "zeroshot"):
            for m in ("pooled", "hard", "g1g0", "ap", "ndcg10", "p10"):
                mine, theirs = r[enc]["primary"][m], ref["cohorts"][coh][enc]["primary"][m]
                for key in ("point",):
                    worst = max(worst, abs(mine[key] - theirs[key])); checked += 1
                for key in ("ci95", "ci90"):
                    for x, y in zip(mine[key], theirs[key]):
                        worst = max(worst, abs(x - y)); checked += 1
    res["reproduction_check"] = {"values_compared": checked, "max_abs_diff": worst}
    print(f"reproduction of confirmatory analysis.json: {checked} values, max |diff| = {worst:.3e}")
    if worst > 1e-12:
        raise SystemExit("reproduction failed; not writing extra metrics")

    for coh, r in (("2022", r22), ("2021", r21)):
        res[coh] = {}
        for enc in ("trained", "zeroshot"):
            res[coh][enc] = {}
            for m in ("pooled", "hard", "g1g0", "ap", "ndcg10", "p10") + EXTRA:
                e = r[enc]["primary"][m]
                if coh == "2022":
                    names = c22["trained"] if enc == "trained" else ["zeroshot"]
                    t, f = lvl22(names, m)
                else:
                    names = c21["trained"] if enc == "trained" else ["zeroshot"]
                    pats = c21["trained_patients"] if enc == "trained" else c21["zeroshot_patients"]
                    t, f = lvl21(names, pats, m)
                res[coh][enc][m] = {"text": t, "fused": f, "delta": e["point"], "ci95": e["ci95"],
                                    "p": e["p"], "n_defined": e["n_defined"], "n_models": len(names)}
    OUT.write_text(json.dumps(res, indent=2) + "\n")
    for coh in ("2022", "2021"):
        for enc in ("trained", "zeroshot"):
            for m in ("pooled", "ap", "ndcg10", "p10") + EXTRA:
                v = res[coh][enc][m]
                print(coh, enc, m, f"{v['text']:.4f} {v['fused']:.4f} {v['delta']:+.5f} "
                      f"[{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}] p={v['p']:.4f} n={v['n_defined']}")


if __name__ == "__main__":
    main()
