#!/usr/bin/env python3
"""GO/PPI ontology-only ranking (POST HOC): rank every candidate partner by φ(anchor, partner) alone.

Primary φ = X (exact GO-BP term Jaccard on pruned annotations, the φ of the AZ-X fusion arm);
secondary φ = P (simGIC on pruned annotations); control φ = S (X with anchor annotations shuffled).
Per-anchor metrics are go_ppi_domain.fusion_confirm.anchor_metrics (tie-aware rank-average AUC;
AP / MRR / nDCG@10 / P@10 with ties in file order), and the query-level bootstrap is
fc.Draws(...).zero_shot() + fc.summarize with the paper's seeds and draw positions, so every CI on
"φ only − zero-shot MPNet text only" is paired. No weight is fitted; validation files are used only by
the φ reproduction gate. Each test file is evaluated once.

Run:  PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/proteins.py
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (GOPPI_IN, OUT, POST_HOC_LABEL, ROOT, env_ok, fmt, fmtd, lib_versions, refuse_rerun,  # noqa: E402
                    sha256_file, strip_T, tie_order_sensitivity, tie_stats, utc, write_json)

sys.path.insert(0, str(ROOT))
from go_ppi_domain import fusion_confirm as fc  # noqa: E402

an = fc.load_script_module("scripts/go_ppi_fusion_confirm/analyze.py", "an_go")
METRICS = fc.METRICS            # pooled, hard, easy, g1g0, ap, rr, ndcg10, p10
AUCS = ("pooled", "hard", "easy", "g1g0")
RANKS = ("ap", "rr", "ndcg10", "p10")
PHIS = {"X": "primary: exact GO-BP term Jaccard, pruned annotations (AZ-X φ)",
        "P": "secondary: simGIC (information-content-weighted hierarchy overlap), pruned annotations",
        "S": "control: X with anchor annotations shuffled across anchors (stored C2 φ)"}
PINS = ROOT / "results/go_ppi_fusion_confirm/pins_r3.json"
REF = ROOT / "results/go_ppi_fusion_confirm/analysis.json"
M3_MPNET = ROOT / "results/m3_baselines/mpnet_reproduction/goppi"
# Same files as the confirmed A/all phi and zero-shot exports in the per-pair archive.
HF_A = ROOT / "results/m3_baselines/_inputs/go_ppi/scores/A/all"
COHORTS = {"A": "goppi_published", "Bclean": "goppi_disjoint", "huri": "goppi_huri"}
NAMES = {"A": "proteins, published split (cohort A)", "Bclean": "proteins, protein-disjoint replication (Bclean, 5 folds)",
         "huri": "proteins, HuRI (literature-independent labels)"}


def load_file(g: str, f: str) -> Dict[str, Any]:
    d = GOPPI_IN / "scores" / g
    with np.load(d / f"phis_{f}.npz", allow_pickle=False) as z:
        out = {k: z[k] for k in z.files}
    with np.load(d / "zeroshot.npz", allow_pickle=False) as z:
        out["text"] = z[f"{f}_text"]
    out["ai"] = fc.AnchorIndex(out["anchors"].astype(object), out["grades"])
    return out


# --------------------------------------------------------------------------- gate
def phi_gate(pins) -> Dict[str, Any]:
    """Recompute φ_X and φ_P of the cohort-A validation file from the record annotations with the confirmed
    matcher (fc.load_index / fc.make_matcher / fc.phi_array) and compare with the stored arrays."""
    sel = json.loads((GOPPI_IN / "scores/A/all/selected_w.json").read_text())
    spec = sel["files"]["validation"]
    path = fc.absp(spec["path"])
    sha_ok = sha256_file(path) == spec["sha256"]
    recs = fc.read_jsonl(path)
    anchors = np.asarray([str(r["resume"]["protein_id"]) for r in recs])
    partners = np.asarray([str(r["job"]["partner_id"]) for r in recs])
    grades = np.asarray([fc.record_grade(r) for r in recs])
    ua = [list(r["resume"].get("skill_uris") or []) for r in recs]
    ub = [list(r["job"].get("skill_uris") or []) for r in recs]
    st = load_file("A/all", "validation")
    order_ok = (np.array_equal(anchors, st["anchors"].astype(str)) and np.array_equal(partners, st["partners"].astype(str))
                and np.array_equal(grades, st["grades"]))
    idx = fc.load_index(fc.PRUNED_INDEX_REL)
    out = {"file": spec["path"], "records": len(recs), "file_sha256_equals_stored": sha_ok, "pair_order_equal": order_ok}
    worst = 0.0
    for v, mode in (("X", "exact"), ("P", "simgic")):
        mine = fc.phi_array(fc.make_matcher(idx, mode), ua, ub)
        d = float(np.max(np.abs(mine - st[f"phi_{v}"])))
        out[f"phi_{v}_max_abs_diff"] = d
        worst = max(worst, d)
    hf = {}
    for f in ("phis_validation.npz", "phis_test.npz", "zeroshot.npz"):
        if (HF_A / f).exists():
            hf[f] = sha256_file(HF_A / f) == sha256_file(GOPPI_IN / "scores/A/all" / f)
    out["stored_copy_sha256_equals_hf_confirmed_export"] = hf
    out["max_abs_diff"] = worst
    out["pass"] = bool(sha_ok and order_ok and worst <= 1e-9 and all(hf.values()))
    return out


def draws_for(pins, n_anchors: Dict[str, int]):
    a = pins["analysis"]
    stA = json.loads((GOPPI_IN / "scores/A/all/selected_w.json").read_text())
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in stA["models"]]
    fractions = [int(n.split("_")[0][1:]) for n in trained]
    dA = fc.Draws(a["rng"]["A"], len(trained), n_anchors["A"], a["B"], strata=fractions,
                  extra_models=len(pins["published_checkpoints"]))
    dBc = fc.Draws(a["rng"]["Bclean"], len(pins["cohortB"]["seeds"]), n_anchors["Bclean"], a["B"])
    dH = fc.Draws(a["rng"]["huri"], len(trained), n_anchors["huri"], a["B"])
    info = {"A": f"fc.Draws({a['rng']['A']}, {len(trained)}, {n_anchors['A']}, {a['B']}, strata=fractions, "
                 f"extra_models={len(pins['published_checkpoints'])}).zero_shot()",
            "Bclean": f"fc.Draws({a['rng']['Bclean']}, {len(pins['cohortB']['seeds'])}, {n_anchors['Bclean']}, {a['B']}).zero_shot()",
            "huri": f"fc.Draws({a['rng']['huri']}, {len(trained)}, {n_anchors['huri']}, {a['B']}).zero_shot()"}
    return {"A": dA.zero_shot(), "Bclean": dBc.zero_shot(), "huri": dH.zero_shot()}, info


def metric_gate(pins) -> Dict[str, Any]:
    """Zero-shot MPNet text-only pooled AUC on cohort A through the same metric and bootstrap calls, against
    the stored unrounded level (M3 reproduction of the confirmed export) and Table II (0.830); plus the
    zero-shot AZ-X Δ pooled AUC against the confirmed analysis.json (point and 95% CI, exact)."""
    G = an.Group(M3_MPNET / "scores" / "A" / "all")
    rec = json.loads((GOPPI_IN / "scores/A/all/selected_w.json").read_text())["models"]["zeroshot"]["arms"]
    D, s, T = an.model_deltas(G.view("validation", "zeroshot"), G.view("test", "zeroshot"), ["AZ-X"], rec)
    dz, _ = draws_for(pins, {"A": G.ai["test"].n, "Bclean": 1, "huri": 1})
    lvl = fc.summarize(T["pooled"][None], dz["A"])["point"]
    st = json.loads((M3_MPNET / "analysis.json").read_text())["cohorts"]["A"]["metrics"]["pooled"]["text"]
    dlt = fc.summarize(D["AZ-X"]["pooled"][None], dz["A"])
    ref = json.loads(REF.read_text())["cohorts"]["A"]["zeroshot"]["estimates"]["AZ-X"]["pooled"]
    out = {"cohort": "A (published split), test file",
           "mpnet_text_pooled_reproduced": lvl, "mpnet_text_pooled_stored": st,
           "stored_source": str(M3_MPNET / "analysis.json") + " cohorts/A/metrics/pooled/text",
           "text_level_exact": lvl == st, "table_ii_3dp": 0.830, "table_ii_match": round(lvl, 3) == 0.830,
           "azx_delta_pooled_reproduced": strip_T(dlt), "azx_delta_pooled_confirmed": {k: ref[k] for k in ("point", "ci95", "p")},
           "confirmed_source": str(REF) + " cohorts/A/zeroshot/estimates/AZ-X/pooled",
           "delta_exact": dlt["point"] == ref["point"] and list(dlt["ci95"]) == list(ref["ci95"]) and dlt["p"] == ref["p"],
           "w_recomputed_equals_stored": s["AZ-X"]["w"] == rec["AZ-X"]["w"], "w": s["AZ-X"]["w"]}
    out["pass"] = bool(out["text_level_exact"] and out["table_ii_match"] and out["delta_exact"] and out["w_recomputed_equals_stored"])
    return out


# --------------------------------------------------------------------------- scoring
def scored(f: Dict[str, Any], v: str, ai=None) -> np.ndarray:
    """The ranked score: φ under the AZ fusion's own normalisation (per-anchor z, fc.anchor_z), i.e. exactly
    the fused score at w = 1. A monotone map of φ within each anchor (constant anchors -> 0)."""
    return fc.anchor_z(f[f"phi_{v}"], f["ai"] if ai is None else ai)


def per_file(f: Dict[str, Any]) -> Dict[str, Any]:
    ai = f["ai"]
    out = {f"PHI_{v}": fc.anchor_metrics(scored(f, v), ai) for v in PHIS}
    out["TEXT"] = fc.anchor_metrics(f["text"], ai)
    return out


def w1_check(f: Dict[str, Any], m_phi: Dict[str, np.ndarray]) -> Dict[str, float]:
    """(a) AZ-X at w = 1 (fc.apply_arm) ranks exactly as the ontology-only score; (b) how far raw
    (unnormalised) φ_X would move the per-anchor metrics."""
    fused = fc.apply_arm("AZ-X", {"w": 1.0}, {"text": f["text"], "phi": {"X": f["phi_X"]}, "ai": f["ai"]})
    m = fc.anchor_metrics(fused, f["ai"])
    r = fc.anchor_metrics(f["phi_X"], f["ai"])
    w1 = raw = rawlvl = 0.0
    for k in METRICS:
        fin = np.isfinite(m_phi[k])
        w1 = max(w1, float(np.max(np.abs(m[k][fin] - m_phi[k][fin]))))
        raw = max(raw, float(np.max(np.abs(r[k][fin] - m_phi[k][fin]))))
        rawlvl = max(rawlvl, abs(float(np.nanmean(r[k]) - np.nanmean(m_phi[k]))))
    return {"fused_w1_minus_phi_only_max_abs_per_anchor": w1, "raw_phi_minus_phi_only_max_abs_per_anchor": raw,
            "raw_phi_minus_phi_only_max_abs_level": rawlvl}


def tie_sens(f: Dict[str, Any], official: Dict[str, np.ndarray], keep=None) -> Dict[str, Any]:
    def fn(perm):
        ai = fc.AnchorIndex(f["anchors"][perm].astype(object), f["grades"][perm])
        assert np.array_equal(ai.anchors, f["ai"].anchors)
        return fc.anchor_metrics(fc.anchor_z(f["phi_X"][perm], ai), ai)
    return tie_order_sensitivity(fn, len(f["grades"]), f["grades"], official, RANKS, AUCS)


def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-reason", default=None)
    args = ap.parse_args()
    t0 = time.time()
    pins = json.loads(PINS.read_text())
    out_files = [OUT / slug / "analysis.json" for slug in COHORTS.values()]
    refuse_rerun(out_files, args.rerun_reason)
    gate = {"phi": phi_gate(pins), "metric": metric_gate(pins), "created_utc": utc()}
    gate["pass"] = bool(gate["phi"]["pass"] and gate["metric"]["pass"])
    write_json(OUT / "gate_proteins.json", fc.json_safe(gate))
    print(json.dumps({"phi_max_abs_diff": gate["phi"]["max_abs_diff"], "phi_pass": gate["phi"]["pass"],
                      "mpnet_pooled": [gate["metric"]["mpnet_text_pooled_reproduced"], gate["metric"]["mpnet_text_pooled_stored"]],
                      "metric_pass": gate["metric"]["pass"]}, indent=1), flush=True)
    if not gate["pass"]:
        raise SystemExit("GATE FAILED (proteins); no test file evaluated")

    # ---- single test evaluation per cohort
    fA = load_file("A/all", "test")
    mA = per_file(fA)
    fH = load_file("huri/all", "test")
    mH = per_file(fH)
    cb = {"folds": {}}
    fB = {}
    for k in range(5):
        f = load_file(f"B/fold_{k}", "test")
        fB[k] = f
        cb["folds"][k] = {"per_model": {"zeroshot": per_file(f)}, "anchors": f["ai"].anchors}
    DB, anchors_B = an.b_matrix(cb, ["zeroshot"], [0, 1, 2, 3, 4])
    bclean = set(pins["derived"]["bclean"]["anchors"])
    cols = np.asarray([i for i, x in enumerate(anchors_B) if x in bclean], dtype=int)
    mB = {n: {m: v[0, cols] for m, v in mets.items()} for n, mets in DB.items()}
    per = {"A": (mA, fA["ai"].anchors), "Bclean": (mB, anchors_B[cols]), "huri": (mH, fH["ai"].anchors)}
    draws, dinfo = draws_for(pins, {c: len(v[1]) for c, v in per.items()})

    # pairs of the analysed anchors (for tie shares): Bclean keeps only Bclean anchors of each fold
    def pairs(c):
        if c == "A":
            return [fA]
        if c == "huri":
            return [fH]
        return [fB[k] for k in range(5)]

    wB = [w1_check(fB[k], cb["folds"][k]["per_model"]["zeroshot"]["PHI_X"]) for k in range(5)]
    checks = {"A": w1_check(fA, mA["PHI_X"]), "huri": w1_check(fH, mH["PHI_X"]),
              "Bclean": {k: max(w[k] for w in wB) for k in wB[0]}}
    import report
    res_all = {}
    for c, slug in COHORTS.items():
        m, anchors = per[c]
        d = draws[c]
        assert len(anchors) == d.n_anchors
        rows = {}
        for v in PHIS:
            rows[v] = {met: {"level": strip_T(fc.summarize(m[f"PHI_{v}"][met][None], d)),
                             "minus_mpnet_text": strip_T(fc.summarize((m[f"PHI_{v}"][met] - m["TEXT"][met])[None], d))}
                       for met in METRICS}
        mp = {met: strip_T(fc.summarize(m["TEXT"][met][None], d)) for met in METRICS}
        keep_anchor = set(anchors)
        ties = {}
        for v in ("X", "P"):
            ph, sc, gr, qu = [], [], [], []
            for f in pairs(c):
                k = np.asarray([a in keep_anchor for a in f["anchors"].astype(str)])
                ph.append(f[f"phi_{v}"][k]); sc.append(scored(f, v)[k])
                gr.append(f["grades"][k]); qu.append(f["anchors"][k].astype(str))
            ties[v] = tie_stats(np.concatenate(ph), np.concatenate(gr), np.concatenate(qu), scored=np.concatenate(sc))
        if c == "Bclean":
            sens = {f"fold_{k}": tie_sens(fB[k], cb["folds"][k]["per_model"]["zeroshot"]["PHI_X"]) for k in range(5)}
            sens["note"] = "per fold over all test anchors of the fold (Bclean is a subset); point levels only"
        else:
            sens = tie_sens(fA if c == "A" else fH, (mA if c == "A" else mH)["PHI_X"])
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "cohort": slug, "cohort_name": NAMES[c],
               "domain": "proteins (GO/PPI)", "score": "φ(anchor, partner) alone, under the AZ fusion's per-anchor z (a monotone map of φ within each "
                                            "anchor, identical to the fused score at w = 1); no text, no fitted weight",
               "phi_variants": PHIS, "primary_phi": "X",
               "test_file": {"A": "A/all test", "Bclean": "B/fold_0..4 test, restricted to the 4,942 Bclean anchors",
                             "huri": "huri/all test (not test_g1u)"}[c],
               "n_anchors": int(len(anchors)),
               "bootstrap": {"B": pins["analysis"]["B"], "draws": dinfo[c],
                             "note": "identical anchor draws to the paper's zero-shot rows; φ-only and MPNet share them (paired)"},
               "metric_functions": "go_ppi_domain.fusion_confirm.anchor_metrics (epf.rank_auc, rank-average ties; "
                                   "epf.ranking_metrics, ties in file order); fc.summarize",
               "levels": rows, "mpnet_zeroshot_text": mp, "tie_shares": ties, "tie_order_sensitivity_phi_X": sens,
               "created_utc": utc()}
        res["checks"] = checks[c]
        res_all[c] = res
        dd = OUT / slug
        write_json(dd / "analysis.json", fc.json_safe(res))
        (dd / "report.md").write_text(report.render(res, "proteins"), encoding="utf-8")
        X = rows["X"]
        print(f"{slug}: pooled {fmt(X['pooled']['level'])} AP {fmt(X['ap']['level'])} hard {fmt(X['hard']['level'])} | "
              f"Δ vs MPNet pooled {fmtd(X['pooled']['minus_mpnet_text'])} AP {fmtd(X['ap']['minus_mpnet_text'])} | "
              f"φ=0 share {ties['X']['phi0_share_mean_over_queries']:.3f}", flush=True)
    run = {"post_hoc": True, "label": POST_HOC_LABEL, "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv),
           "rerun_reason": args.rerun_reason, "libs": lib_versions(), "seconds": round(time.time() - t0, 1),
           "inputs": {"pins_r3_sha256": sha256_file(PINS), "confirmed_analysis_sha256": sha256_file(REF),
                      "phis_sha256": {f"{g}/{f}": sha256_file(GOPPI_IN / "scores" / g / f"phis_{f}.npz")
                                      for g, f in [("A/all", "test"), ("huri/all", "test")] + [(f"B/fold_{k}", "test") for k in range(5)]}},
           "checks": checks, "finished_utc": utc()}
    write_json(OUT / "run_info_proteins.json", fc.json_safe(run))


if __name__ == "__main__":
    main()
