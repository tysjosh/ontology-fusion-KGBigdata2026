#!/usr/bin/env python3
"""TREC-CT post hoc M3 baselines: text score -> score tree -> unchanged confirmatory analysis code.

POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.

  --baseline mpnet      reproduction gate: the stored MPNet zero-shot text through the same pipeline
  --baseline bm25       Okapi BM25 (k1 0.9, b 0.4), patient view as query, trial view as document
  --baseline medcpt     MedCPT query encoder (patient) / article encoder (trial), dot product of [CLS]
  --baseline spubmedbert  S-PubMedBert-MS-MARCO, cosine

The stored per-pair φ, grades, patients and trial ids are reused; only validation_text and test_text
are replaced. Weight selection, metrics and bootstrap are the confirmatory functions
(trials_domain.fusion_confirm, scripts/trials_fusion_confirm/{analyze,score}.py), imported unchanged.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (EMB, MODELS, OUT, POST_HOC_LABEL, ROOT, TRIALS_IN, env_ok, lib_versions, sha256_arr,  # noqa: E402
                    sha256_file, strip_T, utc, write_json)
import rules  # noqa: E402
import texts as TX  # noqa: E402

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

# MRR and Recall@10 from the same per-query ranking rows: identical to
# scripts/trials_rank_extra/trials_rank_extra.py::ppm (installed before any model_deltas call).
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
VARIANTS = ("hierarchy", "exact", "shuffled")
GROUPS22 = ["2022/all"]
GROUPS21 = [f"2021/fold_{k}" for k in range(5)]
RECORDS = {"2022/all": ROOT / "preprocess/trec_ct_splits"}
RECORDS.update({f"2021/fold_{k}": ROOT / f"results/trials_fusion_confirm/dev_local/cv2021/fold_{k}" for k in range(5)})
SMOKE_PATIENTS = ("2021_16", "2021_17", "2021_23")
REF_EXTRA = ROOT / "results/trials_rank_extra/trials_rank_extra.json"
TABLE3 = {"2022": {"pooled": 0.795, "ap": 0.366, "ndcg10": 0.551}, "2021": {"pooled": 0.772, "ap": 0.382, "ndcg10": 0.583}}
BASELINES = {
    "mpnet": {"name": "all-mpnet-base-v2 zero-shot (stored scores; reproduction)", "models": ["mpnet"], "score": "cosine"},
    "bm25": {"name": "Okapi BM25 (k1 0.9, b 0.4)", "models": [], "score": "BM25"},
    "medcpt": {"name": "MedCPT query/article encoders, zero-shot", "models": ["medcpt_query", "medcpt_article"],
               "score": "dot product of [CLS] vectors"},
    "spubmedbert": {"name": "S-PubMedBert-MS-MARCO, zero-shot", "models": ["spubmedbert"], "score": "cosine"},
}


def stored(g: str):
    with np.load(TRIALS_IN / "scores" / g / "zeroshot.npz", allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    sel = json.loads((TRIALS_IN / "scores" / g / "selected_w.json").read_text())
    return d, sel


# --------------------------------------------------------------------------- alignment (f.2 items 2, 4)
def alignment_check(tv: Dict[str, str], rv: Dict[str, str]) -> Dict[str, Any]:
    out = {}
    for g in GROUPS22 + GROUPS21:
        d, _ = stored(g)
        for f in ("validation", "test"):
            recs = [json.loads(x) for x in open(RECORDS[g] / f"{f}.jsonl", encoding="utf-8") if x.strip()]
            pats = np.asarray([r["resume"]["topic_id"] for r in recs])
            ncts = np.asarray([r["job"]["nct_id"] for r in recs])
            if not (np.array_equal(pats, d[f"{f}_patients"].astype(str)) and np.array_equal(ncts, d[f"{f}_nct_ids"].astype(str))):
                raise SystemExit(f"alignment failure {g} {f}")
            bad_t = sum(r["resume"]["encoder_view"].strip() != tv[r["resume"]["topic_id"]] for r in recs)
            bad_r = sum(r["job"]["encoder_view"].strip() != rv[r["job"]["nct_id"]] for r in recs)
            if bad_t or bad_r:
                raise SystemExit(f"text identity failure {g} {f}: {bad_t} patient, {bad_r} trial views differ")
            out[f"{g}/{f}"] = {"n": len(recs), "pairs_equal_stored": True, "views_equal_corpus": True}
    return out


# --------------------------------------------------------------------------- text scorers
class Scorer:
    def __init__(self, baseline: str, run_info: Dict[str, Any]):
        self.baseline = baseline
        self.tv, self.rv = TX.topic_views(), TX.trial_views()
        run_info["alignment"] = alignment_check(self.tv, self.rv)
        self.rkeys = sorted(self.rv)
        self.rpos = {k: i for i, k in enumerate(self.rkeys)}
        self.cache: Dict[str, np.ndarray] = {}
        if baseline == "bm25":
            import bm25
            t0 = time.time()
            self.bm = bm25.BM25([self.rv[k] for k in self.rkeys])
            run_info["bm25_index"] = {"N": self.bm.N, "vocab": len(self.bm.vocab), "avgdl": self.bm.avgdl,
                                      "seconds": round(time.time() - t0, 1), "spec": bm25.SPEC}
            run_info["bm25_known_item"] = self.known_item()
        elif baseline in ("medcpt", "spubmedbert"):
            d = EMB / f"{baseline}_trials"
            self.E = {}
            for side in ("topics", "trials"):
                keys = (d / side / "keys.txt").read_text().split("\n")[:-1]
                E = np.load(d / side / "embeddings.npy").astype(np.float64)
                if baseline == "spubmedbert":
                    E = E / np.linalg.norm(E, axis=1, keepdims=True)
                self.E[side] = (E, {k: i for i, k in enumerate(keys)})
                run_info.setdefault("embeddings", {})[side] = json.loads((d / side / "info.json").read_text())

    def known_item(self) -> Dict[str, Any]:
        """f.2 item 7: label-free known-item test on 200 random trials (title + conditions line)."""
        import bm25
        idx = np.random.default_rng(0).choice(len(self.rkeys), 200, replace=False)
        ranks, tied, zero_frac, tie_share = [], [], [], []
        for i in idx:
            lines = self.rv[self.rkeys[i]].split("\n")
            q = lines[0] + ("\n" + next((l for l in lines if l.startswith("Conditions:")), "") if any(
                l.startswith("Conditions:") for l in lines) else "")
            s = self.bm.scores(q)
            ranks.append(1 + int((s > s[i]).sum()))
            tied.append(int((s == s[i]).sum()) > 1)
            zero_frac.append(float((s == 0).mean()))
            tie_share.append(1 - len(np.unique(s)) / len(s))
        ranks = np.asarray(ranks)
        r1 = ranks == 1
        rate = float(r1.mean())
        return {"n": 200, "rng": "np.random.default_rng(0).choice(48714, 200, replace=False)",
                "rank1_rate": rate, "pass_threshold": 0.9, "pass": rate >= 0.9,
                "rank1_tied_share": float(np.asarray(tied)[r1].mean()) if r1.any() else None,
                "mean_zero_score_fraction": float(np.mean(zero_frac)), "mean_tied_share": float(np.mean(tie_share)),
                "median_rank": float(np.median(ranks)), "frozen_after_check": True, "tokeniser_fix": None}

    def __call__(self, patients: np.ndarray, ncts: np.ndarray) -> np.ndarray:
        patients, ncts = patients.astype(str), ncts.astype(str)
        out = np.empty(len(patients), dtype=np.float64)
        if self.baseline == "bm25":
            for p in np.unique(patients):
                if p not in self.cache:
                    self.cache[p] = self.bm.scores(self.tv[p])
                m = patients == p
                out[m] = self.cache[p][[self.rpos[n] for n in ncts[m]]]
            return out
        Et, it = self.E["topics"]
        Er, ir = self.E["trials"]
        a = Et[[it[p] for p in patients]]
        b = Er[[ir[n] for n in ncts]]
        return np.einsum("ij,ij->i", a, b)


# --------------------------------------------------------------------------- score tree (d.4)
def build_tree(tree: Path, groups: List[str], new_text, grid) -> Dict[str, Any]:
    """Writes <tree>/<group>/{zeroshot.npz, selected_w.json} listing only the zero-shot model."""
    info = {}
    for g in groups:
        d, sel = stored(g)
        if new_text is not None:
            for f in ("validation", "test"):
                t = np.asarray(new_text(d[f"{f}_patients"], d[f"{f}_nct_ids"]), dtype=np.float64)
                if t.shape != d[f"{f}_text"].shape or not np.isfinite(t).all():
                    raise SystemExit(f"bad scores {g} {f}: shape {t.shape} finite {np.isfinite(t).all()}")
                d[f"{f}_text"] = t
        gd = tree / g
        gd.mkdir(parents=True, exist_ok=True)
        np.savez(gd / "zeroshot.npz", **d)
        rec = {"kind": "zeroshot", "checkpoint": None, "sha256": None, "fraction": None, "seed": None,
               "variants": {v: score.selection_record(d["validation_text"], d[f"validation_phi_{v}"],
                                                      {"grades": d["validation_grades"], "queries": d["validation_patients"]},
                                                      grid) for v in VARIANTS}}
        out = {k: v for k, v in sel.items() if k != "models"}
        out["models"] = {"zeroshot": rec}
        out["post_hoc"] = True
        out["label"] = POST_HOC_LABEL
        write_json(gd / "selected_w.json", fc.json_safe(out))
        stored_w = {v: {n: sel["models"]["zeroshot"]["variants"][v][n]["w"] for n in ("global_z", "within_patient_z")}
                    for v in VARIANTS}
        new_w = {v: {n: rec["variants"][v][n]["w"] for n in ("global_z", "within_patient_z")} for v in VARIANTS}
        info[g] = {"selected_w": new_w, "mpnet_stored_w": stored_w,
                   "text_sha256": {f: sha256_arr(d[f"{f}_text"]) for f in ("validation", "test")},
                   "ties": {f: ties(d[f"{f}_text"], d[f"{f}_patients"]) for f in ("validation", "test")}}
    return info


def ties(s, q) -> int:
    q = np.asarray(q).astype(str)
    return int(sum(int(m.sum()) - len(np.unique(s[m])) for m in (q == p for p in np.unique(q))))


# --------------------------------------------------------------------------- smoke (f.2 item 5)
def smoke(scorer, grid) -> Dict[str, bool]:
    """Integrity only, validation subset of 3 patients; no metric value is printed, stored or used."""
    d, _ = stored("2022/all")
    m = np.isin(d["validation_patients"].astype(str), SMOKE_PATIENTS)
    t = np.asarray(scorer(d["validation_patients"][m], d["validation_nct_ids"][m]), dtype=np.float64)
    q = d["validation_patients"][m]
    checks = {"finite": bool(np.isfinite(t).all()),
              "length_equals_stored": len(t) == int(m.sum()),
              "not_constant_within_query": all(len(np.unique(t[q == p])) > 1 for p in SMOKE_PATIENTS)}
    w, _curve = fc.select_weight(fc.zapply(t, fc.zstats(t)), fc.zapply(d["validation_phi_hierarchy"][m],
                                 fc.zstats(d["validation_phi_hierarchy"][m])), d["validation_grades"][m], q, grid)
    checks["selected_w_in_grid"] = w in grid
    del _curve, w, t
    checks["pass"] = all(checks.values())
    return checks


# --------------------------------------------------------------------------- analysis
def text_and_fused(tree: Path, groups: List[str], weights: Dict[str, Any], patients: List[str]):
    """Per-patient text-only and fused (primary: hierarchy φ, global z, selected w) metrics, each patient
    from its own group (the levels_for rule of trials_rank_extra.py)."""
    pos = {p: i for i, p in enumerate(patients)}
    T = {m: np.full(len(patients), np.nan) for m in METRICS}
    F = {m: np.full(len(patients), np.nan) for m in METRICS}
    for g in groups:
        with np.load(tree / g / "zeroshot.npz", allow_pickle=False) as z:
            d = {k: z[k] for k in z.files}
        pats = fc.sort_topics(set(d["test_patients"]))
        ts, ps = fc.zstats(d["validation_text"]), fc.zstats(d["validation_phi_hierarchy"])
        ttz, tpz = fc.zapply(d["test_text"], ts), fc.zapply(d["test_phi_hierarchy"], ps)
        w = weights[g]
        t = ppm(ttz, d["test_grades"], d["test_patients"], pats)
        f = ppm(fc.fuse(ttz, tpz, w), d["test_grades"], d["test_patients"], pats)
        for m in METRICS:
            for i, p in enumerate(pats):
                T[m][pos[p]] = t[m][i]
                F[m][pos[p]] = f[m][i]
    return T, F


def analyse(root: Path, pins) -> Dict[str, Any]:
    a = pins["analysis"]
    grid, B = a["weight_grid"], a["B"]
    out = {}
    _, sel22 = stored("2022/all")
    n_tr22 = sum(1 for n in sel22["models"] if sel22["models"][n]["kind"] != "zeroshot")
    c22 = an.assemble_2022(root["2022"], grid)
    D22 = an.D_2022(c22, ["zeroshot"])
    w22 = {"2022/all": c22["weights"]["zeroshot"]["primary"]}
    T22, F22 = text_and_fused(root["2022"], GROUPS22, w22, c22["patients"])
    C, P22 = fc.draw_indices(np.random.default_rng(a["rng"]["2022"]), n_tr22, len(c22["patients"]), B)
    out["2022"] = {"patients": c22["patients"], "D": D22, "T": T22, "F": F22, "P": P22, "n_trained_draw": n_tr22,
                   "weights": {"2022/all": c22["weights"]["zeroshot"]}}
    cv = pins["cohort2021"]
    c21 = an.assemble_2021(root["2021"], grid, cv["seeds"], cv["n_folds"])
    if c21["D_trained"] or c21["complete_folds"]:
        raise SystemExit("unexpected trained block in a zero-shot-only tree")
    pats21 = c21["zeroshot_patients"]
    w21 = {f"2021/{k}": v["zeroshot"]["primary"] for k, v in c21["weights"].items()}
    T21, F21 = text_and_fused(root["2021"], GROUPS21, w21, pats21)
    C, P21 = fc.draw_indices(np.random.default_rng(a["rng"]["2021"]), len(cv["seeds"]), len(pats21), B)
    out["2021"] = {"patients": pats21, "D": c21["D_zeroshot"], "T": T21, "F": F21, "P": P21, "n_trained_draw": len(cv["seeds"]),
                   "weights": {f"2021/{k}": v["zeroshot"] for k, v in c21["weights"].items()}}
    for y in ("2022", "2021"):
        Cz = np.zeros((B, 1), dtype=int)
        out[y]["Cz"] = Cz
        out[y]["est"] = an.estimate_block(out[y]["D"], Cz, out[y]["P"])
        out[y]["decisions"] = an.decisions(out[y]["est"], a["alpha"], ("H1z", "H2z"), a["c2_pass_ub"], a["equivalence_bound"])
    return out


def unexposed52(res21, D, pins) -> Dict[str, Any]:
    closed = set(pins["cohort2021"]["exposed_topics_closed"])
    sub = [p for p in res21["patients"] if p not in closed]
    s = an.subset_analysis(D, res21["patients"], sub, pins, pins["analysis"]["B"], 1, True, ("H1z", "H2z"))
    s.pop("holm")
    return s


def level(x: np.ndarray) -> float:
    return fc.point_stat(np.asarray(x)[None])


def summary_block(new, ref, y, pins, trained_levels) -> Dict[str, Any]:
    """Levels, Δ, contrasts (3) and (4), reading-rule labels and strength tier for one cohort."""
    r = new[y]
    met = {}
    for m in METRICS:
        L = (r["T"][m] - ref[y]["T"][m])[None]
        G = r["D"]["primary"][m] - ref[y]["D"]["primary"][m]          # (1, n_patients)
        met[m] = {"text": level(r["T"][m]), "fused": level(r["F"][m]), "delta": strip_T(r["est"]["primary"][m]),
                  "text_minus_mpnet": strip_T(fc.summarize(L, r["Cz"], r["P"])),
                  "delta_minus_mpnet_delta": strip_T(fc.summarize(G, r["Cz"], r["P"])),
                  "mpnet_text": level(ref[y]["T"][m]), "mpnet_delta": strip_T(ref[y]["est"]["primary"][m])}
        met[m]["fused_minus_text_ci95_excludes_zero"] = bool(met[m]["delta"]["ci95"][0] > 0 or met[m]["delta"]["ci95"][1] < 0)
    labels = {m: rules.reading_label(met[m]["delta"], met[m]["delta_minus_mpnet_delta"]) for m in ("pooled", "ap")}
    tier = rules.strength_tier(met["pooled"]["text_minus_mpnet"], met["pooled"]["text"], trained_levels[y])
    controls = {c: {m: strip_T(r["est"][c][m]) for m in METRICS} for c in r["est"] if c != "primary"}
    out = {"metrics": met, "reading_rule": labels, "strength_tier": tier,
           "trained_mpnet_text_pooled_reference": trained_levels[y],
           "controls": controls, "selected_w": {g: {c: w for c, w in v.items()} for g, v in r["weights"].items()},
           "n_patients": len(r["patients"]),
           "protocol_machinery_not_used_for_decisions": r["decisions"]}
    if y == "2021":
        Lw = {"primary": {m: (r["T"][m] - ref[y]["T"][m])[None] for m in METRICS}}
        Gw = {"primary": {m: r["D"]["primary"][m] - ref[y]["D"]["primary"][m] for m in METRICS}}
        u = {"delta": unexposed52(r, r["D"], pins), "text_minus_mpnet": unexposed52(r, Lw, pins),
             "delta_minus_mpnet_delta": unexposed52(r, Gw, pins)}
        out["sensitivity_unexposed52"] = strip_T(u)
        out["sensitivity_unexposed52"]["note"] = "descriptive; 52 closed-unexposed patients (75 − 23 exposed_topics_closed)"
    return out


# --------------------------------------------------------------------------- reproduction gate (f.2 item 1)
def reproduction(res, pins, tree_info) -> Dict[str, Any]:
    ref = json.loads((TRIALS_IN / "analysis.json").read_text())
    extra = json.loads(REF_EXTRA.read_text())
    worst = {"analysis_json": 0.0, "rank_extra_delta": 0.0, "levels": 0.0, "unexposed_closed": 0.0}
    n = {k: 0 for k in worst}
    ptdiff = 0.0
    ndef_ok = True
    for y in ("2022", "2021"):
        st = ref["cohorts"][y]["zeroshot"]
        for c, mets in st.items():
            if c not in res[y]["est"]:
                continue
            for m, s in mets.items():
                mine = res[y]["est"][c][m]
                for k in ("point", "p"):
                    worst["analysis_json"] = max(worst["analysis_json"], abs(mine[k] - s[k])); n["analysis_json"] += 1
                ptdiff = max(ptdiff, abs(mine["point"] - s["point"]))
                ndef_ok &= mine["n_defined"] == s["n_defined"]
                for k in ("ci95", "ci90", "ci975"):
                    for x, z in zip(mine[k], s[k]):
                        worst["analysis_json"] = max(worst["analysis_json"], abs(x - z)); n["analysis_json"] += 1
        for m in METRICS:
            e = extra[y]["zeroshot"][m]
            mine = res[y]["est"]["primary"][m]
            worst["rank_extra_delta"] = max(worst["rank_extra_delta"], abs(mine["point"] - e["delta"]),
                                            *(abs(x - z) for x, z in zip(mine["ci95"], e["ci95"])))
            n["rank_extra_delta"] += 3
            for k, arr in (("text", res[y]["T"][m]), ("fused", res[y]["F"][m])):
                worst["levels"] = max(worst["levels"], abs(level(arr) - e[k])); n["levels"] += 1
    u = unexposed52(res["2021"], res["2021"]["D"], pins)
    su = ref["sensitivity_2021"]["unexposed_closed"]["zeroshot"]
    for m, s in su["primary"].items():
        mine = u["primary"][m]
        worst["unexposed_closed"] = max(worst["unexposed_closed"], abs(mine["point"] - s["point"]),
                                        *(abs(x - z) for x, z in zip(mine["ci95"], s["ci95"])))
        n["unexposed_closed"] += 3
    w_ok = all(v["selected_w"] == v["mpnet_stored_w"] for v in tree_info.values())
    mx = max(worst.values())
    passed = (mx <= 1e-12 and w_ok) or (w_ok and ndef_ok and ptdiff == 0.0 and mx <= 1e-9)
    mism = []
    for y in ("2022", "2021"):
        for m, v in TABLE3[y].items():
            lv = level(res[y]["T"][m])
            if round(lv, 3) != v:
                mism.append({"cohort": y, "metric": m, "unrounded": lv, "table_iii": v,
                             "note": "reference is the unrounded stored value (trials_rank_extra.json); not a gate failure"})
    return {"pass": bool(passed), "max_abs_diff": worst, "values_compared": n, "weights_equal_stored": w_ok,
            "n_defined_equal": ndef_ok, "tolerance": "1e-12 (fallback: w, points and n_defined exact, CI ≤ 1e-9)",
            "orchestrator_tolerance_levels": 1e-4, "levels_within_1e-4": worst["levels"] <= 1e-4,
            "paper_rounding_mismatches": mism,
            "references": {"analysis_json": str(TRIALS_IN / "analysis.json"),
                           "analysis_json_sha256": sha256_file(TRIALS_IN / "analysis.json"),
                           "trials_rank_extra_json": str(REF_EXTRA), "trials_rank_extra_sha256": sha256_file(REF_EXTRA)}}


# --------------------------------------------------------------------------- main
def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True, choices=list(BASELINES))
    ap.add_argument("--rerun-reason", default=None, help="required to repeat a run whose analysis exists")
    args = ap.parse_args()
    t0 = time.time()
    pins = json.loads((TRIALS_IN / "pins_r2.json").read_text())
    a = pins["analysis"]
    grid = a["weight_grid"]
    bl = args.baseline
    extra = json.loads(REF_EXTRA.read_text())
    trained_levels = {y: extra[y]["trained"]["pooled"]["text"] for y in ("2022", "2021")}

    # MPNet reference tree (stored scores through the same builder)
    mp_dir = OUT / "mpnet_reproduction" / "trials"
    mp_root = {"2022": mp_dir / "scores", "2021": mp_dir / "scores"}
    if bl == "mpnet" or not (mp_dir / "analysis.json").exists():
        mp_info = build_tree(mp_dir / "scores", GROUPS22 + GROUPS21, None, grid)
    ref = analyse(mp_root, pins)

    if bl == "mpnet":
        gate = reproduction(ref, pins, mp_info)
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": "mpnet", "gate": gate,
               "cohorts": {y: summary_block(ref, ref, y, pins, trained_levels) for y in ("2022", "2021")},
               "tree": mp_info, "created_utc": utc(), "seconds": round(time.time() - t0, 1),
               "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv)}
        write_json(mp_dir / "analysis.json", fc.json_safe(res))
        print(json.dumps(gate, indent=2))
        if not gate["pass"]:
            raise SystemExit("REPRODUCTION GATE FAILED: stop; no new baseline may be scored")
        return

    gate_file = OUT / "mpnet_reproduction" / "trials" / "analysis.json"
    if not gate_file.exists() or not json.loads(gate_file.read_text())["gate"]["pass"]:
        raise SystemExit("reproduction gate has not passed; refusing to evaluate a new baseline")
    dirs = {"2022": OUT / f"{bl}_trec2022", "2021": OUT / f"{bl}_trec2021cv"}
    reruns = []
    for d in dirs.values():
        if (d / "analysis.json").exists():
            if not args.rerun_reason:
                raise SystemExit(f"{d}/analysis.json exists: test already evaluated; pass --rerun-reason")
            old = json.loads((d / "run_info.json").read_text())
            reruns = old.get("reruns", [])
    if args.rerun_reason:
        reruns.append({"utc": utc(), "reason": args.rerun_reason})
    info: Dict[str, Any] = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": bl, "description": BASELINES[bl]["name"],
                            "score_function": BASELINES[bl]["score"],
                            "models": {k: {"repo": MODELS[k][0], "revision": MODELS[k][1]} for k in BASELINES[bl]["models"]},
                            "command": " ".join(["PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1",
                                                 sys.executable] + sys.argv),
                            "seeds": {"bootstrap_rng": a["rng"], "B": a["B"],
                                      "draws": "fc.draw_indices(default_rng(seed), n_trained, n_patients, B); zero-shot "
                                               "reuses P with C = 0 (n_trained 19 for 2022, 3 for 2021)"},
                            "libs": lib_versions(), "started_utc": utc(), "reruns": reruns,
                            "inputs": {"pins_r2_sha256": sha256_file(TRIALS_IN / "pins_r2.json"),
                                       "stored_zeroshot_npz_sha256": {g: sha256_file(TRIALS_IN / "scores" / g / "zeroshot.npz")
                                                                      for g in GROUPS22 + GROUPS21},
                                       "trials_jsonl_sha256": sha256_file(TX.TRIALS), "topics_jsonl_sha256": sha256_file(TX.TOPICS)}}
    scorer = Scorer(bl, info)
    if bl == "bm25" and not info["bm25_known_item"]["pass"]:
        raise SystemExit(f"BM25 known-item check failed: {info['bm25_known_item']}")
    info["smoke"] = smoke(scorer, grid)
    if not info["smoke"]["pass"]:
        raise SystemExit(f"smoke failed: {info['smoke']}")
    if bl == "bm25":   # f.2 item 9: determinism before any evaluation
        det = dirs["2022"] / "_determinism"
        if det.exists():
            shutil.rmtree(det)
        i1 = build_tree(dirs["2022"] / "scores", GROUPS22, scorer, grid)
        scorer.cache.clear()
        i2 = build_tree(det, GROUPS22, scorer, grid)
        with np.load(dirs["2022"] / "scores/2022/all/zeroshot.npz") as z1, np.load(det / "2022/all/zeroshot.npz") as z2:
            same = all(np.array_equal(z1[f"{f}_text"], z2[f"{f}_text"]) and sha256_arr(z1[f"{f}_text"]) == sha256_arr(z2[f"{f}_text"])
                       for f in ("validation", "test"))
        shutil.rmtree(det)
        info["determinism"] = {"pass": bool(same), "check": "BM25 2022 scored twice; validation_text and test_text "
                                                           "byte-identical (np.array_equal and sha256 of tobytes)"}
        if not same:
            raise SystemExit("BM25 determinism failed")
        tinfo = dict(i1)
    else:
        tinfo = build_tree(dirs["2022"] / "scores", GROUPS22, scorer, grid)
    tinfo.update(build_tree(dirs["2021"] / "scores", GROUPS21, scorer, grid))
    for d in tinfo.values():
        d.pop("mpnet_stored_w")
    info["tree"] = tinfo
    info["scoring_done_utc"] = utc()

    # single test evaluation per baseline x cohort
    new = analyse({"2022": dirs["2022"] / "scores", "2021": dirs["2021"] / "scores"}, pins)
    cohorts = {"2022": "trec2022", "2021": "trec2021cv"}
    for y, slug in cohorts.items():
        blk = summary_block(new, ref, y, pins, trained_levels)
        # fused-score ties at the selected primary w
        fused_ties = {}
        for g in (GROUPS22 if y == "2022" else GROUPS21):
            with np.load(dirs[y] / "scores" / g / "zeroshot.npz") as z:
                d = {k: z[k] for k in z.files}
            w = new[y]["weights"][g]["primary"]
            fused_ties[g] = {f: ties(fc.fuse(fc.zapply(d[f"{f}_text"], fc.zstats(d["validation_text"])),
                                             fc.zapply(d[f"{f}_phi_hierarchy"], fc.zstats(d["validation_phi_hierarchy"])), w),
                                     d[f"{f}_patients"]) for f in ("validation", "test")}
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": bl, "description": BASELINES[bl]["name"],
               "cohort": slug, "domain": "trials", "ontology": "MeSH (hierarchy-aware overlap φ)",
               "fusion": "validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)",
               "bootstrap": "query-level (patients), B = 2000, the paper's seeds and draw positions",
               "created_utc": utc(), **blk}
        if y == "2021":
            res["pre_test_exposure"] = ("trials smoke and selection use 2021 topics that are 2021-CV test patients "
                                        "(protocol §0 exposed_topics)")
        if bl == "bm25":
            res["literature_context"] = {"kusa2023_bm25plus_all_fields": {"2022": {"ndcg10": 0.437, "p10": 0.312},
                                                                          "2021": {"ndcg10": 0.462, "p10": 0.276}},
                                         "caveat": "full-corpus retrieval with TREC gains 0/1/2; ours re-ranks the judged "
                                                   "pool with gains 0/1/3, so literature values are a lower plausibility bound"}
        ri = dict(info)
        ri["tree"] = {g: v for g, v in tinfo.items() if g.startswith(y)}
        ri["fused_ties_primary"] = fused_ties
        ri["finished_utc"] = utc()
        ri["seconds"] = round(time.time() - t0, 1)
        if y == "2021":
            ri["pre_test_exposure"] = res["pre_test_exposure"]
        write_json(dirs[y] / "analysis.json", fc.json_safe(res))
        write_json(dirs[y] / "run_info.json", fc.json_safe(ri))
        import report
        (dirs[y] / "report.md").write_text(report.render(res, ri), encoding="utf-8")
        print(f"{slug}: text pooled {res['metrics']['pooled']['text']:.4f} Δ {res['metrics']['pooled']['delta']['point']:+.4f} "
              f"{res['metrics']['pooled']['delta']['ci95']} labels {res['reading_rule']} tier {res['strength_tier']}")


if __name__ == "__main__":
    main()
