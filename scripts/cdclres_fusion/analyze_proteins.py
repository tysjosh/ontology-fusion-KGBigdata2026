#!/usr/bin/env python3
"""Single published-split and HuRI test evaluation of the protein 2x2 (random-window vs GO-guided
training negatives, both with the GO-ordinal loss, x text only vs + GO fusion), with the paper's
unchanged analysis code (an.model_deltas re-fits every arm on validation and raises if w differs from
the frozen selected_w.json; fc.summarize two-level bootstrap over models x anchors).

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
from common import (APUB_DIR, GO_ARMS, GO_STORED_A, INPUTS, MODEL_DRAW_SEED, OUT, POST_HOC_LABEL,  # noqa: E402
                    PROT_ARMS, SEEDS, env_ok, eval_code_hashes, lib_versions, meta_dir, read_json, refuse_rerun,
                    require_gate, run_name, strip_T, utc, write_json, checkpoint_records)
import prot_lib as PL  # noqa: E402
import report  # noqa: E402
import rules  # noqa: E402

fc, an = PL.fc, PL.an
METRICS = fc.METRICS               # pooled, hard, easy, g1g0, ap, rr, ndcg10, p10
COPRIMARY = ("pooled", "ap", "hard")
PRIMARY = "AZ-X"
CONTROLS = ("AZ-S", "X-S", "GZ-P")
COHORTS = ("published", "huri")


def g4(t0) -> Dict[str, Any]:
    """Global pooled test AUC of all 65 heads (stored eval_test), on the stored evaluation's own
    embedding source (fresh 384-token encode of the published test texts, MPS)."""
    import fresh_encode as FE
    from sklearn.metrics import roc_auc_score
    fresh = FE.load("go_test", "mps")
    with np.load(GO_STORED_A / "phis_test.npz") as z:
        g = z["grades"]
    if not np.array_equal(fresh["grades"], g):
        raise SystemExit("G4: fresh grades differ")
    y = (g == 2).astype(int)
    pp = PL.Prepared(PL.pins())
    rows, worst = [], 0.0
    for arm in PROT_ARMS:
        for s in SEEDS:
            st = read_json(meta_dir("proteins", arm, s) / "eval_test/phase1_evaluation_results.json")
            a = float(roc_auc_score(y, fc.text_scores(fresh, PL.ckpt_path("proteins", arm, s), pp.ctx.config)))
            ap = float(roc_auc_score(y, pp.text("test", arm, s)))
            d = abs(a - st["metrics"]["auc_roc"])
            worst = max(worst, d)
            rows.append({"run": run_name("proteins", arm, s), "stored": st["metrics"]["auc_roc"], "reproduced": a,
                         "abs_diff": d, "paper_path_global_auc": ap, "dataset_size_equal": st["dataset_size"] == len(y)})
    return {"what": "global pooled test AUC (grade 2 vs rest, 22,341 pairs) of the 65 heads, fresh MPS encode at "
                    "max_seq_length 384 (the stored eval_test numbers' source)",
            "tolerance": 1e-4, "max_abs_diff": worst, "rows": rows,
            "fresh_encode": read_json(FE.DIR / "go_test_mps.json"), "seconds": round(time.time() - t0, 1),
            "passed": bool(worst <= 1e-4 and all(r["dataset_size_equal"] for r in rows))}


def per_model(arm: str):
    """{cohort: {"D": [...], "T": [...], "states": [...]}} for the 5 seeds of one arm."""
    GA = an.Group(OUT / f"proteins_{arm}_published" / "scores" / "A" / "all")
    GH = an.Group(OUT / f"proteins_{arm}_huri" / "scores" / "huri" / "all")
    out = {c: {"D": [], "T": [], "w": []} for c in COHORTS}
    names = [f"f100_s{s}" for s in SEEDS]
    if list(GA.meta["models"]) != names or list(GH.meta["models"]) != names:
        raise SystemExit(f"{arm}: model order")
    for m in names:
        rec = GA.meta["models"][m]["arms"]
        for c, tst in (("published", GA.view("test", m)), ("huri", GH.view("test", m))):
            D, st, tm = an.model_deltas(GA.view("validation", m), tst, PL.ARMS, rec)
            out[c]["D"].append(D)
            out[c]["T"].append(tm)
            out[c]["w"].append({a: st[a]["w"] for a in st})
    out["anchors"] = {"published": GA.ai["test"].anchors, "huri": GH.ai["test"].anchors}
    return out


def make_pop(parts: List[Dict[str, Any]], cohort: str) -> Dict[str, Any]:
    Ds = [d for p in parts for d in p[cohort]["D"]]
    Ts = [t for p in parts for t in p[cohort]["T"]]
    D = an.stack(Ds)
    T = {m: np.stack([t[m] for t in Ts]) for m in METRICS}
    F = {m: T[m] + D[PRIMARY][m] for m in METRICS}
    ws = [w for p in parts for w in p[cohort]["w"]]
    return {"D": D, "T": T, "F": F, "w": ws}


def block(pop, draws) -> Dict[str, Any]:
    out = {"text": {}, "fused": {}, "delta": {}, "controls": {c: {} for c in CONTROLS}}
    for m in METRICS:
        out["text"][m] = fc.summarize(pop["T"][m], draws)
        out["fused"][m] = fc.summarize(pop["F"][m], draws)
        out["delta"][m] = fc.summarize(pop["D"][PRIMARY][m], draws)
        for c in CONTROLS:
            out["controls"][c][m] = fc.summarize(pop["D"][c][m], draws)
    ws = [w[PRIMARY] for w in pop["w"]]
    out["selected_w_primary"] = {"values": ws, "share_w0": float(np.mean(np.asarray(ws) == 0)), "n_models": len(ws),
                                 "GZ-P": [w["GZ-P"] for w in pop["w"]]}
    return out


def contrast(O, R, bO, bR, draws_shared, paired: bool) -> Dict[str, Any]:
    out = {"I": {}, "L": {}, "F": {}, "pairing": "seed-paired, shared model draws" if paired else
           "independent model draws, shared anchor draws (replicate difference)"}
    for m in METRICS:
        if paired:
            out["I"][m] = fc.summarize(O["D"][PRIMARY][m] - R["D"][PRIMARY][m], draws_shared)
            out["L"][m] = fc.summarize(O["T"][m] - R["T"][m], draws_shared)
            out["F"][m] = fc.summarize(O["F"][m] - R["F"][m], draws_shared)
        else:
            for k, key in (("I", "delta"), ("L", "text"), ("F", "fused")):
                d = fc.summarize_T(bO[key][m]["_T"] - bR[key][m]["_T"], bO[key][m]["point"] - bR[key][m]["point"],
                                   [bO[key][m]["n_defined"], bR[key][m]["n_defined"]])
                out[k][m] = d
    return out


def labels(bO, bR, con) -> Dict[str, Any]:
    return {m: {"label": rules.label(bO["delta"][m], bR["delta"][m], con["I"][m], fc.tost_state),
                "text_level_change": rules.level_change(con["L"][m])} for m in COPRIMARY}


def apub_block(dA) -> Dict[str, Any]:
    """Reference only: the 15 published unmasked InfoNCE heads (five fractions) from the stored arrays."""
    pins = PL.pins()
    P = an.Group(APUB_DIR)
    pub = [f"f{r['fraction']}_s{r['seed']}" for r in pins["published_checkpoints"]]
    per = [an.model_deltas(P.view("validation", m), P.view("test", m), ["AZ-X", "GZ-P"], P.meta["models"][m]["arms"])
           for m in pub]
    D = an.stack([x[0] for x in per])
    T = {m: np.stack([x[2][m] for x in per]) for m in METRICS}
    out = {"models": pub, "text": {}, "fused": {}, "delta": {}, "delta_GZ-P": {}}
    dP = dA.with_models(dA.C_extra, len(pub))
    for m in METRICS:
        out["text"][m] = fc.summarize(T[m], dP)
        out["fused"][m] = fc.summarize(T[m] + D["AZ-X"][m], dP)
        out["delta"][m] = fc.summarize(D["AZ-X"][m], dP)
        out["delta_GZ-P"][m] = fc.summarize(D["GZ-P"][m], dP)
    return out, {"D": D, "T": T, "pub": pub}


def main():
    env_ok()
    gate = require_gate()
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-reason", default=None)
    args = ap.parse_args()
    t0 = time.time()
    pins = PL.pins()
    a = pins["analysis"]
    B = a["B"]
    pops = PROT_ARMS + ["gopooled", "goselected"]
    dirs = [OUT / f"proteins_{p}_{c}" for p in pops for c in COHORTS] + [OUT / "proteins_apub_published"]
    reruns = refuse_rerun(dirs, args.rerun_reason)
    G4 = g4(t0)
    print(f"G4 max |Δ| {G4['max_abs_diff']:.2e}", flush=True)
    if not G4["passed"]:
        write_json(OUT / "_gate" / "g4_proteins_FAILED.json", G4)
        raise SystemExit("G4 integrity failed: no result written")
    sel_arm = read_json(INPUTS / "go_arm_selection.json")["selected"]
    # ---------------- single test evaluation (both cohorts)
    per = {}
    for arm in PROT_ARMS:
        per[arm] = per_model(arm)
        print(f"  {arm} scored ({time.time() - t0:.0f}s)", flush=True)
    stA = read_json(GO_STORED_A / "selected_w.json")
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in stA["models"]]
    fractions = [int(n.split("_")[0][1:]) for n in trained]
    res_c, labels_all, blocks_all, contrasts_all = {}, {}, {}, {}
    for c in COHORTS:
        anchors = per["randwin"]["anchors"][c]
        for arm in PROT_ARMS:
            if not np.array_equal(per[arm]["anchors"][c], anchors):
                raise SystemExit(f"{arm} {c}: anchor order")
        if c == "published":
            dQ = fc.Draws(a["rng"]["A"], len(trained), len(anchors), B, strata=fractions,
                          extra_models=len(pins["published_checkpoints"]))
        else:
            dQ = fc.Draws(a["rng"]["huri"], len(trained), len(anchors), B)
        rng2 = np.random.default_rng(MODEL_DRAW_SEED[c])
        d5 = dQ.with_models(rng2.integers(0, 5, size=(B, 5)), 5)
        d60 = dQ.with_models(rng2.integers(0, 60, size=(B, 60)), 60)
        P = {arm: make_pop([per[arm]], c) for arm in PROT_ARMS}
        P["gopooled"] = make_pop([per[x] for x in GO_ARMS], c)
        P["goselected"] = P[sel_arm]
        blocks = {arm: block(P[arm], d5) for arm in PROT_ARMS}
        blocks["gopooled"] = block(P["gopooled"], d60)
        blocks["goselected"] = blocks[sel_arm]
        R = P["randwin"]
        con = {arm: contrast(P[arm], R, blocks[arm], blocks["randwin"], d5, True) for arm in GO_ARMS}
        con["gopooled"] = contrast(P["gopooled"], R, blocks["gopooled"], blocks["randwin"], None, False)
        con["goselected"] = con[sel_arm]
        lab = {p: labels(blocks[p], blocks["randwin"], con[p]) for p in GO_ARMS + ["gopooled", "goselected"]}
        blocks_all[c], contrasts_all[c], labels_all[c] = blocks, con, lab
        res_c[c] = {"n_anchors": int(len(anchors)), "query_draw_seed": list(dQ.seed), "model_draw_seed": MODEL_DRAW_SEED[c]}
        if c == "published":
            ab, raw = apub_block(dQ)
            # optional f100-only A-pub line (3 seeds), descriptive: model draws after C5, C60
            f100 = [i for i, n in enumerate(raw["pub"]) if n.startswith("f100_")]
            d3 = dQ.with_models(rng2.integers(0, 3, size=(B, 3)), 3)
            ab["f100_only"] = {"models": [raw["pub"][i] for i in f100],
                               "text": {m: fc.summarize(raw["T"][m][f100], d3) for m in METRICS},
                               "delta": {m: fc.summarize(raw["D"]["AZ-X"][m][f100], d3) for m in METRICS}}
            blocks_all[c]["apub"] = ab
    rules_doc = read_json(INPUTS / "arm_rules.json")["proteins"]
    cov = read_json(INPUTS / "go_arm_coverage.json")
    desc = {"published": "published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; "
                         "weights from the published validation file (5,587 pairs)",
            "huri": "HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; "
                    "weights from the published validation file"}
    common = {"post_hoc": True, "label": POST_HOC_LABEL, "domain": "proteins",
              "fusion": "primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by "
                        "validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P "
                        "(global z, validation nDCG@10)",
              "primary_populations": {"R": "randwin (5 seeds, GO-ordinal loss, random 34% windows)",
                                      "O": "all 12 GO-guided arms pooled (60 models)",
                                      "O_secondary": f"{sel_arm} (selected on validation text pooled AUC)"},
              "loss_and_text_note": "all protein cells use the GO-ordinal loss (InfoNCE + STRING-evidence ranking "
                                    "penalties, no GO term in the loss) and unmasked protein text",
              "created_utc": utc()}

    def boot_desc(c):
        q = a["rng"]["A"] if c == "published" else a["rng"]["huri"]
        return (f"two-level (models × anchors), B = {B}; anchor draws of fc.Draws({q}) as the paper; model draws "
                f"default_rng({MODEL_DRAW_SEED[c]}): C5 (5 seed positions, every 5-seed population), then C60 "
                f"(pooled GO arms)" + ("; A-pub uses the paper's extra-model draws, then C3 for its f100 line"
                                       if c == "published" else ""))
    res = {**common, "cohorts": {c: {**res_c[c], "cohort_description": desc[c], "bootstrap": boot_desc(c),
                                     "populations": strip_T(blocks_all[c]), "contrasts_vs_randwin": strip_T(contrasts_all[c]),
                                     "labels": labels_all[c]} for c in COHORTS},
           "arm_rules": rules_doc, "coverage": cov, "G4": G4, "metrics": list(METRICS), "coprimary": list(COPRIMARY),
           "go_arm_selected_on_validation": sel_arm}
    write_json(OUT / "_analysis" / "proteins.json", fc.json_safe(res))
    info = {"post_hoc": True, "label": POST_HOC_LABEL, "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv),
            "gate": gate, "G4": G4, "reruns": reruns, "libs": lib_versions(), "eval_code_sha256": eval_code_hashes(),
            "B": B, "coverage": cov, "seconds": round(time.time() - t0, 1), "finished_utc": utc(),
            "prior_test_exposure": "all 65 heads already had a stored global published-split test AUC (eval_test); "
                                   "nothing is selected on test",
            "single_test_evaluation": "one analyze_proteins.py invocation; every published-split and HuRI test metric "
                                      "of every arm computed here"}
    for c in COHORTS:
        for p in pops:
            d = OUT / f"proteins_{p}_{c}"
            rname = sel_arm if p == "goselected" else p
            rule = rules_doc.get(rname) or {"rule": "all 12 GO-guided rules pooled"}
            sel = {"population": p, "cohort": c, "cohort_description": desc[c], "bootstrap": boot_desc(c), "rule": rule,
                   "block": strip_T(blocks_all[c][p]), "query_draw_seed": res_c[c]["query_draw_seed"],
                   "model_draw_seed": res_c[c]["model_draw_seed"]}
            if p in cov and p != "index_sha256":
                sel["coverage_note"] = (f"{cov[p]['n_unannotated']} of {cov[p]['n_anchors']} training anchors without an "
                                        f"annotation in the arm's GO branch draw full-pool random negatives")
            if p != "randwin":
                sel["contrast_vs_randwin"] = strip_T(contrasts_all[c][p])
                sel["randwin_block"] = strip_T(blocks_all[c]["randwin"])
                sel["labels"] = labels_all[c][p]
            out = fc.json_safe({**common, **sel, "metrics": list(METRICS), "coprimary": list(COPRIMARY)})
            d.mkdir(parents=True, exist_ok=True)
            write_json(d / "analysis.json", out)
            members = GO_ARMS if p == "gopooled" else [rname]
            write_json(d / "run_info.json", fc.json_safe({**info, "population": p, "cohort": c,
                                                          "checkpoints": checkpoint_records("proteins", members),
                                                          "query_draw_seed": res_c[c]["query_draw_seed"],
                                                          "model_draw_seed": res_c[c]["model_draw_seed"]}))
            (d / "report.md").write_text(report.render(out), encoding="utf-8")
    ab = strip_T(blocks_all["published"]["apub"])
    d = OUT / "proteins_apub_published"
    d.mkdir(parents=True, exist_ok=True)
    out = fc.json_safe({**common, "population": "apub", "cohort": "published", "cohort_description": desc["published"],
                        "bootstrap": boot_desc("published"),
                        "rule": {"rule": "reference only: 15 published unmasked InfoNCE heads, five training fractions "
                                         "(f10-f100 x s13/s21/s42), uniform random negatives; stored arrays, arms AZ-X "
                                         "and GZ-P"},
                        "block": {"text": ab["text"], "fused": ab["fused"], "delta": ab["delta"],
                                  "controls": {"GZ-P": ab["delta_GZ-P"]},
                                  "selected_w_primary": {"values": "stored", "share_w0": None, "n_models": 15}},
                        "f100_only": ab["f100_only"], "metrics": list(METRICS), "coprimary": list(COPRIMARY)})
    out["block"]["selected_w_primary"] = {"values": [read_json(APUB_DIR / "selected_w.json")["models"][m]["arms"]["AZ-X"]["w"]
                                                     for m in ab["models"]], "n_models": 15}
    ws = np.asarray(out["block"]["selected_w_primary"]["values"])
    out["block"]["selected_w_primary"]["share_w0"] = float(np.mean(ws == 0))
    write_json(d / "analysis.json", out)
    write_json(d / "run_info.json", fc.json_safe({**info, "population": "apub", "cohort": "published"}))
    (d / "report.md").write_text(report.render(out), encoding="utf-8")
    for c in COHORTS:
        b = blocks_all[c]
        print(f"{c}: R text {b['randwin']['text']['pooled']['point']:.4f} Δ_R {b['randwin']['delta']['pooled']['point']:+.4f}; "
              f"O text {b['gopooled']['text']['pooled']['point']:.4f} Δ_O {b['gopooled']['delta']['pooled']['point']:+.4f}; "
              f"labels {labels_all[c]['gopooled']}", flush=True)
    print(f"proteins done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
