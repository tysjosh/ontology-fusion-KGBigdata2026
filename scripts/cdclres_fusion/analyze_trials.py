#!/usr/bin/env python3
"""Single TREC-CT 2022 test evaluation of the 2x2 (random-window vs MeSH-guided training negatives x
text only vs + MeSH fusion), with the paper's unchanged analysis code (an.assemble_2022 re-derives
every w and raises if it differs from the frozen selected_w.json; fc.summarize two-level bootstrap).

Order: gate check -> refuse re-run -> G4 integrity (aborts before any output) -> all metrics -> write.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (HFR, INPUTS, MODEL_DRAW_SEED, OUT, POST_HOC_LABEL, SEEDS, TRIALS_ARMS, TRIALS_FAMILY,  # noqa: E402
                    TRIALS_MESH_ARMS, TRIALS_PRIMARY_O, env_ok, eval_code_hashes, lib_versions, read_json,
                    refuse_rerun, require_gate, strip_T, utc, write_json, checkpoint_records)
import report  # noqa: E402
import rules  # noqa: E402
import trials_lib as TL  # noqa: E402

fc, an = TL.fc, TL.an
METRICS = TL.METRICS                 # pooled, hard, g1g0, ap, ndcg10, p10, rr, r10
COPRIMARY = ("pooled", "ap")
CONTROLS = ("C1_exact", "C2_shuffled", "hier_minus_C2", "sens_within_patient_z")
COHORT = "trec2022"


def scores_root(arm: str) -> Path:
    return OUT / f"trials_{arm}_{COHORT}" / "scores"


def g4(t0) -> Dict[str, Any]:
    """Global pooled test AUC of the 10 checkpoints scored on 2022 before (stored test2022_summary),
    on the stored evaluation's own embedding source (fresh 384-token encode, MPS)."""
    import fresh_encode as FE
    from sklearn.metrics import roc_auc_score
    summ = read_json(HFR / TRIALS_FAMILY / "test2022_summary.json")
    fresh = FE.load("trials_test", "mps")
    prep = TL.prepared(TL.pins())["test"]
    if not np.array_equal(fresh["grades"], prep["grades"]):
        raise SystemExit("G4: fresh test grades differ from the prepared file")
    y = (prep["grades"] == 2).astype(int)
    rows, worst = [], 0.0
    for arm in ("randwin", TRIALS_PRIMARY_O):
        for r in summ["arms"][arm]["paired"]:
            s = r["seed"]
            a = float(roc_auc_score(y, TL.text(fresh, arm, s)))
            ap = float(roc_auc_score(y, TL.text(prep, arm, s)))
            d = abs(a - r["metrics"]["pooled_auc"])
            worst = max(worst, d)
            rows.append({"arm": arm, "seed": s, "stored": r["metrics"]["pooled_auc"], "reproduced": a, "abs_diff": d,
                         "paper_path_global_auc": ap})
    by = {(x["arm"], x["seed"]): x for x in rows}
    deltas = [by[(TRIALS_PRIMARY_O, s)]["reproduced"] - by[("randwin", s)]["reproduced"] for s in SEEDS]
    old = summ["arms"][TRIALS_PRIMARY_O]["mean_deltas"]["pooled_auc"]
    out = {"what": "global pooled 2022 test AUC (grade 2 vs rest, 35,394 pairs) of the 10 checkpoints in "
                   "test2022_summary.json, fresh MPS encode at max_seq_length 384 (the stored numbers' source)",
           "tolerance": 1e-4, "max_abs_diff": worst, "rows": rows,
           "old_mean_delta_pooled_auc": {"stored": old, "recomputed": float(np.mean(deltas)),
                                         "abs_diff": abs(float(np.mean(deltas)) - old)},
           "fresh_encode": read_json(FE.DIR / "trials_test_mps.json"), "seconds": round(time.time() - t0, 1)}
    out["passed"] = bool(worst <= 1e-4 and out["old_mean_delta_pooled_auc"]["abs_diff"] <= 1e-4)
    return out


def load_arm(arm: str, grid, patients=None) -> Dict[str, Any]:
    root = scores_root(arm)
    c = an.assemble_2022(root, grid)                       # raises if any recomputed w != frozen w
    if patients is not None and c["patients"] != patients:
        raise SystemExit(f"{arm}: patient list differs")
    D = an.D_2022(c, c["trained"])
    sel, data = an.load_group(root / "2022" / "all")
    T, F = {m: [] for m in METRICS}, {m: [] for m in METRICS}
    for n in c["trained"]:
        w = c["weights"][n]["primary"]
        if w != sel["models"][n]["variants"]["hierarchy"]["global_z"]["w"]:
            raise SystemExit(f"{arm} {n}: primary w differs from selected_w.json")
        t, f = TL.text_levels(data[n], c["patients"], w)
        for m in METRICS:
            T[m].append(t[m])
            F[m].append(f[m])
    T = {m: np.stack(v) for m, v in T.items()}
    F = {m: np.stack(v) for m, v in F.items()}
    for m in METRICS:   # Δ of the paper's analysis equals the difference of the two levels, per model and patient
        if not np.allclose(np.nan_to_num(F[m] - T[m]), np.nan_to_num(D["primary"][m]), atol=1e-12, rtol=0):
            raise SystemExit(f"{arm}: fused − text != D primary for {m}")
    return {"c": c, "D": D, "T": T, "F": F, "models": c["trained"], "weights": c["weights"],
            "seeds": [sel["models"][n]["seed"] for n in c["trained"]]}


def stackpop(arms: List[Dict[str, Any]]) -> Dict[str, Any]:
    D = {cond: {m: np.concatenate([a["D"][cond][m] for a in arms]) for m in METRICS} for cond in arms[0]["D"]}
    return {"D": D, "T": {m: np.concatenate([a["T"][m] for a in arms]) for m in METRICS},
            "F": {m: np.concatenate([a["F"][m] for a in arms]) for m in METRICS},
            "weights": {f"{i}:{n}": w for i, a in enumerate(arms) for n, w in a["weights"].items()}}


def block(pop, C, P) -> Dict[str, Any]:
    out = {"text": {}, "fused": {}, "delta": {}, "controls": {c: {} for c in CONTROLS}}
    for m in METRICS:
        out["text"][m] = fc.summarize(pop["T"][m], C, P)
        out["fused"][m] = fc.summarize(pop["F"][m], C, P)
        out["delta"][m] = fc.summarize(pop["D"]["primary"][m], C, P)
        for c in CONTROLS:
            out["controls"][c][m] = fc.summarize(pop["D"][c][m], C, P)
    ws = [v["primary"] for v in pop["weights"].values()]
    out["selected_w_primary"] = {"values": ws, "share_w0": float(np.mean(np.asarray(ws) == 0)), "n_models": len(ws)}
    return out


def contrast(O, R, bO, bR, C_shared, P, paired: bool) -> Dict[str, Any]:
    """I = Δ_O − Δ_R, L = text_O − text_R, F = fused_O − fused_R."""
    out = {"I": {}, "L": {}, "F": {}, "pairing": "seed-paired, shared model draws" if paired else
           "independent model draws, shared patient draws (replicate difference)"}
    for m in METRICS:
        if paired:
            out["I"][m] = fc.summarize(O["D"]["primary"][m] - R["D"]["primary"][m], C_shared, P)
            out["L"][m] = fc.summarize(O["T"][m] - R["T"][m], C_shared, P)
            out["F"][m] = fc.summarize(O["F"][m] - R["F"][m], C_shared, P)
        else:
            out["I"][m] = rules.diff_T(bO["delta"][m], bR["delta"][m], fc.boot_p, fc.ci)
            out["L"][m] = rules.diff_T(bO["text"][m], bR["text"][m], fc.boot_p, fc.ci)
            out["F"][m] = rules.diff_T(bO["fused"][m], bR["fused"][m], fc.boot_p, fc.ci)
    return out


def labels(bO, bR, con) -> Dict[str, Any]:
    return {m: {"label": rules.label(bO["delta"][m], bR["delta"][m], con["I"][m], fc.equivalence_state),
                "text_level_change": rules.level_change(con["L"][m])} for m in COPRIMARY}


def main():
    env_ok()
    gate = require_gate()
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-reason", default=None)
    args = ap.parse_args()
    t0 = time.time()
    pins = TL.pins()
    a = pins["analysis"]
    grid, B = a["weight_grid"], a["B"]
    pops = TRIALS_ARMS + ["meshpooled", "paperf100"]
    dirs = [OUT / f"trials_{p}_{COHORT}" for p in pops]
    reruns = refuse_rerun(dirs, args.rerun_reason)
    G4 = g4(t0)
    print(f"G4 max |Δ| {G4['max_abs_diff']:.2e}; old mean Δ {G4['old_mean_delta_pooled_auc']}", flush=True)
    if not G4["passed"]:
        write_json(OUT / "_gate" / "g4_trials_FAILED.json", G4)
        raise SystemExit("G4 integrity failed: no result written")
    # ---------------- single test evaluation
    arms = {}
    for arm in TRIALS_ARMS:
        arms[arm] = load_arm(arm, grid, arms["randwin"]["c"]["patients"] if arms else None)
        if arms[arm]["seeds"] != SEEDS:
            raise SystemExit(f"{arm}: seed order {arms[arm]['seeds']}")
    patients = arms["randwin"]["c"]["patients"]
    ref = load_arm_ref(grid, patients)
    C19, P = fc.draw_indices(np.random.default_rng(a["rng"]["2022"]), 19, len(patients), B)
    rng2 = np.random.default_rng(MODEL_DRAW_SEED[COHORT])
    C5 = rng2.integers(0, 5, size=(B, 5))
    Cpool = rng2.integers(0, 30, size=(B, 30))
    pooled = stackpop([arms[x] for x in TRIALS_MESH_ARMS])
    blocks = {arm: block(arms[arm], C5, P) for arm in TRIALS_ARMS}
    blocks["meshpooled"] = block(pooled, Cpool, P)
    blocks["paperf100"] = block(ref, C5, P)
    R = arms["randwin"]
    contrasts = {arm: contrast(arms[arm], R, blocks[arm], blocks["randwin"], C5, P, True) for arm in TRIALS_MESH_ARMS}
    contrasts["meshpooled"] = contrast(pooled, R, blocks["meshpooled"], blocks["randwin"], None, P, False)
    contrasts["paperf100"] = contrast(ref, R, blocks["paperf100"], blocks["randwin"], C5, P, True)
    lab = {p: labels(blocks[p], blocks["randwin"], contrasts[p]) for p in TRIALS_MESH_ARMS + ["meshpooled"]}
    rules_doc = read_json(INPUTS / "arm_rules.json")["trials"]
    cov = read_json(INPUTS / "trials_arm_coverage.json")
    common = {"post_hoc": True, "label": POST_HOC_LABEL, "domain": "trials", "cohort": COHORT,
              "cohort_description": "TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation "
                                    "patients (3,108 pairs)",
              "fusion": "primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro "
                        "nDCG@10 (ties → smaller w)",
              "bootstrap": f"two-level (models × patients), B = {B}; patient draws P of default_rng({a['rng']['2022']}) "
                           f"after the paper's 19-model c*; model draws default_rng({MODEL_DRAW_SEED[COHORT]}): C5 "
                           "(5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)",
              "primary_populations": {"R": "randwin (5 seeds)", "O": f"{TRIALS_PRIMARY_O} (5 seeds; selected on validation "
                                                                     "by the decomposition study before any 2022 scoring)",
                                      "O_secondary": "all 6 MeSH arms pooled (30 models)"},
              "n_patients": len(patients), "created_utc": utc()}
    res = {**common, "populations": strip_T(blocks), "contrasts_vs_randwin": strip_T(contrasts), "labels": lab,
           "arm_rules": rules_doc, "coverage": cov, "G4": G4, "metrics": list(METRICS), "coprimary": list(COPRIMARY)}
    write_json(OUT / "_analysis" / f"trials_{COHORT}.json", fc.json_safe(res))
    info = {"post_hoc": True, "label": POST_HOC_LABEL, "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv),
            "gate": gate, "G4": G4, "reruns": reruns, "libs": lib_versions(), "eval_code_sha256": eval_code_hashes(),
            "query_draw_seed": a["rng"]["2022"], "model_draw_seed": MODEL_DRAW_SEED[COHORT], "B": B,
            "coverage": cov, "seconds": round(time.time() - t0, 1), "finished_utc": utc(),
            "prior_test_exposure": "randwin and disease_exact_not_relevant (10 checkpoints) were scored once on 2022 "
                                   "with a global AUC by the decomposition study; the other 25 MeSH checkpoints never",
            "single_test_evaluation": "one analyze_trials.py invocation; every 2022 test metric of every arm computed here"}
    for p, d in zip(pops, dirs):
        sel = {"population": p, "rule": rules_doc.get(p) or ({"rule": "all 6 MeSH-guided rules pooled"} if p == "meshpooled"
               else {"rule": "paper's 2022 InfoNCE models, uniform random negatives over the whole pool (reference)"}),
               "block": strip_T(blocks[p])}
        if p != "randwin":
            sel["contrast_vs_randwin"] = strip_T(contrasts[p])
            sel["randwin_block"] = strip_T(blocks["randwin"])
        if p in lab:
            sel["labels"] = lab[p]
        out = fc.json_safe({**common, **sel, "metrics": list(METRICS), "coprimary": list(COPRIMARY)})
        write_json(d / "analysis.json", out)
        members = {"meshpooled": TRIALS_MESH_ARMS, "paperf100": []}.get(p, [p])
        write_json(d / "run_info.json", fc.json_safe({**info, "population": p,
                                                      "checkpoints": checkpoint_records("trials", members)}))
        (d / "report.md").write_text(report.render(out), encoding="utf-8")
    o = blocks[TRIALS_PRIMARY_O]
    print(f"trials done in {time.time() - t0:.0f}s: R text {blocks['randwin']['text']['pooled']['point']:.4f} "
          f"Δ_R {blocks['randwin']['delta']['pooled']['point']:+.4f}; O text {o['text']['pooled']['point']:.4f} "
          f"Δ_O {o['delta']['pooled']['point']:+.4f}; labels {lab[TRIALS_PRIMARY_O]}")


def load_arm_ref(grid, patients):
    root = OUT / f"trials_paperf100_{COHORT}" / "scores"
    c = an.assemble_2022(root, grid)
    if c["patients"] != patients:
        raise SystemExit("reference patient list differs")
    sel, data = an.load_group(root / "2022" / "all")
    D = an.D_2022(c, c["trained"])
    T, F = {m: [] for m in METRICS}, {m: [] for m in METRICS}
    for n in c["trained"]:
        t, f = TL.text_levels(data[n], patients, c["weights"][n]["primary"])
        for m in METRICS:
            T[m].append(t[m])
            F[m].append(f[m])
    if [sel["models"][n]["seed"] for n in c["trained"]] != SEEDS:
        raise SystemExit("reference seed order")
    return {"D": D, "T": {m: np.stack(v) for m, v in T.items()}, "F": {m: np.stack(v) for m, v in F.items()},
            "weights": c["weights"]}


if __name__ == "__main__":
    main()
