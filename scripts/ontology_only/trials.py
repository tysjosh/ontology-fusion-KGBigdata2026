#!/usr/bin/env python3
"""TREC-CT ontology-only ranking (POST HOC): rank every candidate trial by φ(patient, trial) alone.

Primary φ = hierarchy-credited MeSH similarity (the paper's primary trials φ); secondary φ = exact
MeSH descriptor overlap; control φ = hierarchy with patient MeSH sets shuffled (stored C2 φ).
Per-patient metrics are trials_domain.fusion_confirm.per_patient_metrics plus MRR and Recall@10 from the
same ranking rows (the ppm wrapper of trials_rank_extra.py / the M3 runner); tie-aware rank-average AUC,
ranking metrics with ties in file order. Bootstrap: fc.draw_indices(default_rng(seed), n_trained,
n_patients, 2000) with the zero-shot model axis Cz = 0, i.e. the same patient draws as the paper's
zero-shot rows, so every CI on "φ only − zero-shot MPNet text only" is paired. No weight is fitted;
validation files are used only by the φ reproduction gate. Each test file is evaluated once.

Run:  PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/trials.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (OUT, POST_HOC_LABEL, ROOT, TRIALS_IN, env_ok, fmt, fmtd, lib_versions, refuse_rerun,  # noqa: E402
                    sha256_file, strip_T, tie_order_sensitivity, tie_stats, utc, write_json)

sys.path.insert(0, str(ROOT))
from trials_domain import fusion_confirm as fc  # noqa: E402


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


an = _load("scripts/trials_fusion_confirm/analyze.py", "an_tr")
score = _load("scripts/trials_fusion_confirm/score.py", "score_tr")

# MRR and Recall@10 from the same per-query ranking rows (identical to trials_rank_extra.py::ppm).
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
METRICS = fc.METRICS        # pooled, hard, g1g0, ap, ndcg10, p10, rr, r10
AUCS = ("pooled", "hard", "g1g0")
RANKS = ("ap", "ndcg10", "p10", "rr", "r10")
PHIS = {"hierarchy": "primary: hierarchy-credited MeSH similarity",
        "exact": "secondary: exact MeSH descriptor overlap",
        "shuffled": "control: hierarchy φ with patient MeSH sets shuffled across patients (stored C2 φ)"}
PINS = TRIALS_IN / "pins_r2.json"
REF = TRIALS_IN / "analysis.json"            # confirmed trials analysis.json (sha256 equals the HF return copy)
REF_EXTRA = ROOT / "results/trials_rank_extra/trials_rank_extra.json"
M3_MPNET = ROOT / "results/m3_baselines/mpnet_reproduction/trials/scores"
VAL22 = ROOT / "preprocess/trec_ct_splits/validation.jsonl"
COHORTS = {"2022": "trec2022", "2021": "trec2021cv"}
NAMES = {"2022": "TREC-CT 2022 (50 patients)", "2021": "TREC-CT 2021, 5-fold cross-validation (75 patients)"}
EXPLORATORY = {"hierarchy": 0.696, "exact": 0.638, "shuffled": 0.503, "hard_hierarchy_within_patient": 0.511,
               "source": "findings_trials_where_ontology_helps.md L96-122 (exploratory note, not shipped)"}


def stored(g: str):
    with np.load(TRIALS_IN / "scores" / g / "zeroshot.npz", allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    sel = json.loads((TRIALS_IN / "scores" / g / "selected_w.json").read_text())
    return d, sel


# --------------------------------------------------------------------------- gate
def phi_gate() -> Dict[str, Any]:
    """Recompute hierarchy and exact φ of the TREC-CT 2022 validation file from the record MeSH sets with the
    confirmed matchers (fc.build_matchers(score.load_config()), fc.phi_scores) and compare with the stored arrays."""
    d, sel = stored("2022/all")
    sha_ok = sha256_file(VAL22) == sel["validation"]["sha256"]
    recs = fc.read_jsonl(VAL22)
    pats = np.asarray([r["resume"]["topic_id"] for r in recs])
    ncts = np.asarray([r["job"]["nct_id"] for r in recs])
    order_ok = np.array_equal(pats, d["validation_patients"].astype(str)) and np.array_equal(ncts, d["validation_nct_ids"].astype(str))
    tu = [list(r["resume"].get("skill_uris") or []) for r in recs]
    ru = [list(r["job"].get("skill_uris") or []) for r in recs]
    matchers = fc.build_matchers(score.load_config())
    out = {"file": str(VAL22.relative_to(ROOT)), "records": len(recs), "file_sha256_equals_stored": sha_ok,
           "pair_order_equal": bool(order_ok)}
    worst = 0.0
    for v in ("hierarchy", "exact"):
        mine = fc.phi_scores(matchers[v], tu, ru)
        dd = float(np.max(np.abs(mine - d[f"validation_phi_{v}"])))
        out[f"phi_{v}_max_abs_diff"] = dd
        worst = max(worst, dd)
    out["max_abs_diff"] = worst
    out["pass"] = bool(sha_ok and order_ok and worst <= 1e-9)
    return out


def draws(pins, year: str, n_p: int):
    a = pins["analysis"]
    if year == "2022":
        _, sel = stored("2022/all")
        n_c = sum(1 for n in sel["models"] if sel["models"][n]["kind"] != "zeroshot")
    else:
        n_c = len(pins["cohort2021"]["seeds"]) if isinstance(pins["cohort2021"]["seeds"], list) else pins["cohort2021"]["seeds"]
    _, P = fc.draw_indices(np.random.default_rng(a["rng"][year]), n_c, n_p, a["B"])
    Cz = np.zeros((a["B"], 1), dtype=int)
    return Cz, P, f"fc.draw_indices(default_rng({a['rng'][year]}), {n_c}, {n_p}, {a['B']}); Cz = 0 (zero-shot)"


def metric_gate(pins) -> Dict[str, Any]:
    """Zero-shot MPNet text-only pooled AUC on TREC-CT 2022 against the stored unrounded confirmed level
    (trials_rank_extra.json, computed from the confirmed export), plus the zero-shot primary Δ pooled AUC
    against the confirmed analysis.json (point, 95% CI, p; exact)."""
    d, _ = stored("2022/all")
    pats = fc.sort_topics(set(d["test_patients"]))
    T = ppm(fc.zapply(d["test_text"], fc.zstats(d["validation_text"])), d["test_grades"], d["test_patients"], pats)
    lvl = fc.point_stat(T["pooled"][None])
    st = json.loads(REF_EXTRA.read_text())["2022"]["zeroshot"]["pooled"]["text"]
    grid = pins["analysis"]["weight_grid"]
    c22 = an.assemble_2022(M3_MPNET, grid)
    Dz = an.D_2022(c22, ["zeroshot"])
    Cz, P, _ = draws(pins, "2022", len(c22["patients"]))
    est = fc.summarize(Dz["primary"]["pooled"], Cz, P)
    ref = json.loads(REF.read_text())["cohorts"]["2022"]["zeroshot"]["primary"]["pooled"]
    out = {"cohort": "TREC-CT 2022, test file (50 patients)",
           "mpnet_text_pooled_reproduced": lvl, "mpnet_text_pooled_stored": st,
           "stored_source": str(REF_EXTRA) + " 2022/zeroshot/pooled/text", "text_level_exact": lvl == st,
           "table_iii_3dp": 0.795, "table_iii_match": round(lvl, 3) == 0.795,
           "primary_delta_pooled_reproduced": strip_T(est), "primary_delta_pooled_confirmed": {k: ref[k] for k in ("point", "ci95", "p")},
           "confirmed_source": str(REF) + " cohorts/2022/zeroshot/primary/pooled",
           "confirmed_sha256": sha256_file(REF),
           "delta_exact": est["point"] == ref["point"] and list(est["ci95"]) == list(ref["ci95"]) and est["p"] == ref["p"],
           "patients_equal": pats == c22["patients"]}
    out["pass"] = bool(out["text_level_exact"] and out["table_iii_match"] and out["delta_exact"] and out["patients_equal"])
    return out


# --------------------------------------------------------------------------- scoring
def scored(d: Dict[str, Any], v: str) -> np.ndarray:
    """The ranked score: φ under the fusion's own normalisation (validation-file global z, fc.zstats/zapply),
    i.e. exactly the fused score at w = 1. This is a monotone map of φ; it only merges floating-point
    near-ties of φ (differences ~1e-18), which raw φ would order arbitrarily."""
    return fc.zapply(d[f"test_phi_{v}"], fc.zstats(d[f"validation_phi_{v}"]))


def group_metrics(d: Dict[str, Any], pats: List[str]) -> Dict[str, Dict[str, np.ndarray]]:
    tg, tq = d["test_grades"], d["test_patients"]
    out = {f"PHI_{v}": ppm(scored(d, v), tg, tq, pats) for v in PHIS}
    out["TEXT"] = ppm(fc.zapply(d["test_text"], fc.zstats(d["validation_text"])), tg, tq, pats)
    return out


def w1_check(d, pats, m_phi) -> Dict[str, float]:
    """(a) The fused score at w = 1 (fc.fuse of the validation-file global z scores) ranks exactly as the
    ontology-only score; (b) how far raw (unnormalised) φ would move the per-patient metrics."""
    ttz = fc.zapply(d["test_text"], fc.zstats(d["validation_text"]))
    m = ppm(fc.fuse(ttz, scored(d, "hierarchy"), 1.0), d["test_grades"], d["test_patients"], pats)
    r = ppm(d["test_phi_hierarchy"], d["test_grades"], d["test_patients"], pats)
    w1 = raw = rawlvl = 0.0
    for k in METRICS:
        fin = np.isfinite(m_phi[k])
        w1 = max(w1, float(np.max(np.abs(m[k][fin] - m_phi[k][fin]))))
        raw = max(raw, float(np.max(np.abs(r[k][fin] - m_phi[k][fin]))))
        rawlvl = max(rawlvl, abs(float(np.nanmean(r[k]) - np.nanmean(m_phi[k]))))
    return {"fused_w1_minus_phi_only_max_abs_per_patient": w1, "raw_phi_minus_phi_only_max_abs_per_patient": raw,
            "raw_phi_minus_phi_only_max_abs_level": rawlvl}


def tie_sens(d, pats, official) -> Dict[str, Any]:
    s, g, q = scored(d, "hierarchy"), d["test_grades"], d["test_patients"]
    return tie_order_sensitivity(lambda p: ppm(s[p], g[p], q[p], pats), len(g), g, official, RANKS, AUCS)


def place(per_fold, patients):
    pos = {p: i for i, p in enumerate(patients)}
    out = {}
    for pats, mets in per_fold:
        for n, mm in mets.items():
            for m, v in mm.items():
                arr = out.setdefault(n, {}).setdefault(m, np.full(len(patients), np.nan))
                for i, p in enumerate(pats):
                    arr[pos[p]] = v[i]
    return out


def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-reason", default=None)
    args = ap.parse_args()
    t0 = time.time()
    pins = json.loads(PINS.read_text())
    refuse_rerun([OUT / s / "analysis.json" for s in COHORTS.values()], args.rerun_reason)
    gate = {"phi": phi_gate(), "metric": metric_gate(pins), "created_utc": utc()}
    gate["pass"] = bool(gate["phi"]["pass"] and gate["metric"]["pass"])
    write_json(OUT / "gate_trials.json", fc.json_safe(gate))
    print(json.dumps({"phi_max_abs_diff": gate["phi"]["max_abs_diff"], "phi_pass": gate["phi"]["pass"],
                      "mpnet_pooled": [gate["metric"]["mpnet_text_pooled_reproduced"], gate["metric"]["mpnet_text_pooled_stored"]],
                      "metric_pass": gate["metric"]["pass"]}, indent=1), flush=True)
    if not gate["pass"]:
        raise SystemExit("GATE FAILED (trials); no test file evaluated")

    # ---- single test evaluation per cohort
    per: Dict[str, Any] = {}
    d22, _ = stored("2022/all")
    p22 = fc.sort_topics(set(d22["test_patients"]))
    m22 = group_metrics(d22, p22)
    per["2022"] = {"patients": p22, "m": m22, "groups": [(d22, p22)],
                   "checks": w1_check(d22, p22, m22["PHI_hierarchy"]),
                   "tie_sens": tie_sens(d22, p22, m22["PHI_hierarchy"])}
    folds, groups, sens, w1 = [], [], {}, {}
    for k in range(5):
        d, _ = stored(f"2021/fold_{k}")
        pk = fc.sort_topics(set(d["test_patients"]))
        mk = group_metrics(d, pk)
        folds.append((pk, mk))
        groups.append((d, pk))
        sens[f"fold_{k}"] = tie_sens(d, pk, mk["PHI_hierarchy"])
        w1[f"fold_{k}"] = w1_check(d, pk, mk["PHI_hierarchy"])
    p21 = fc.sort_topics([p for pk, _ in folds for p in pk])
    assert len(p21) == 75 and len(set(p21)) == 75
    sens["note"] = "per fold (each fold's own 15 patients); point levels only"
    per["2021"] = {"patients": p21, "m": place(folds, p21), "groups": groups,
                   "checks": {k: max(v[k] for v in w1.values()) for k in next(iter(w1.values()))}, "tie_sens": sens}
    import report
    for y, slug in COHORTS.items():
        r = per[y]
        m = r["m"]
        Cz, P, dinfo = draws(pins, y, len(r["patients"]))
        rows = {v: {met: {"level": strip_T(fc.summarize(m[f"PHI_{v}"][met][None], Cz, P)),
                          "minus_mpnet_text": strip_T(fc.summarize((m[f"PHI_{v}"][met] - m["TEXT"][met])[None], Cz, P))}
                    for met in METRICS} for v in PHIS}
        mp = {met: strip_T(fc.summarize(m["TEXT"][met][None], Cz, P)) for met in METRICS}
        ties = {v: tie_stats(np.concatenate([d[f"test_phi_{v}"] for d, _ in r["groups"]]),
                             np.concatenate([d["test_grades"] for d, _ in r["groups"]]),
                             np.concatenate([d["test_patients"].astype(str) for d, _ in r["groups"]]),
                             scored=np.concatenate([scored(d, v) for d, _ in r["groups"]])) for v in ("hierarchy", "exact")}
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "cohort": slug, "cohort_name": NAMES[y],
               "domain": "clinical trials (TREC-CT)",
               "score": "φ(patient, trial) alone, under the fusion's validation-file global z (a monotone map of φ, "
                        "identical to the fused score at w = 1); no text, no fitted weight",
               "phi_variants": PHIS, "primary_phi": "hierarchy",
               "test_file": {"2022": "2022/all test", "2021": "2021/fold_0..4 test, each patient from its own fold"}[y],
               "n_patients": len(r["patients"]),
               "bootstrap": {"B": pins["analysis"]["B"], "draws": dinfo,
                             "note": "identical patient draws to the paper's zero-shot rows; φ-only and MPNet share them (paired)"},
               "metric_functions": "trials_domain.fusion_confirm.per_patient_metrics + MRR/Recall@10 from the same "
                                   "epf.ranking_metrics rows (rank-average AUC ties; ranking ties in file order); fc.summarize",
               "levels": rows, "mpnet_zeroshot_text": mp, "tie_shares": ties, "tie_order_sensitivity_phi_hierarchy": r["tie_sens"],
               "checks": r["checks"], "exploratory_reference_not_for_paper": EXPLORATORY, "created_utc": utc()}
        write_json(OUT / slug / "analysis.json", fc.json_safe(res))
        (OUT / slug / "report.md").write_text(report.render(res, "trials"), encoding="utf-8")
        H = rows["hierarchy"]
        print(f"{slug}: pooled {fmt(H['pooled']['level'])} AP {fmt(H['ap']['level'])} hard {fmt(H['hard']['level'])} | "
              f"Δ vs MPNet pooled {fmtd(H['pooled']['minus_mpnet_text'])} AP {fmtd(H['ap']['minus_mpnet_text'])} | "
              f"φ=0 share {ties['hierarchy']['phi0_share_mean_over_queries']:.3f}", flush=True)
    run = {"post_hoc": True, "label": POST_HOC_LABEL, "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv),
           "rerun_reason": args.rerun_reason, "libs": lib_versions(), "seconds": round(time.time() - t0, 1),
           "inputs": {"pins_r2_sha256": sha256_file(PINS), "confirmed_analysis_sha256": sha256_file(REF),
                      "zeroshot_npz_sha256": {g: sha256_file(TRIALS_IN / "scores" / g / "zeroshot.npz")
                                              for g in ["2022/all"] + [f"2021/fold_{k}" for k in range(5)]}},
           "finished_utc": utc()}
    write_json(OUT / "run_info_trials.json", fc.json_safe(run))


if __name__ == "__main__":
    main()
