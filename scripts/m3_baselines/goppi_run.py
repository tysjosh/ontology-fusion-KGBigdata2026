#!/usr/bin/env python3
"""GO/PPI post hoc M3 baselines: per-protein text score -> score tree -> unchanged confirmatory analysis code.

POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.

  --baseline mpnet        reproduction gate: stored MPNet zero-shot text through the same pipeline,
                          plus the protein-text identity check against the masked MPNet chunks
  --baseline spubmedbert  S-PubMedBert-MS-MARCO cosine on the masked protein views
  --baseline medcpt       MedCPT article encoder on both protein views, dot product of [CLS]
  --baseline esm2_150m | esm2_35m   ESM-2 mean-pooled embedding cosine on STRING v12 sequences

Stored φ, grades, anchors/partners and validation/test files are reused; only the text score is new.
Weight selection (AZ-X primary, AZ-S shuffled control, GZ-P secondary), per-anchor metrics and the
query-level bootstrap are go_ppi_domain.fusion_confirm and scripts/go_ppi_fusion_confirm/analyze.py,
imported unchanged.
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
from common import (EMB, GOPPI_IN, MODELS, OUT, POST_HOC_LABEL, ROOT, env_ok, lib_versions, sha256_arr,  # noqa: E402
                    sha256_file, strip_T, utc, write_json)
import rules  # noqa: E402
import texts as TX  # noqa: E402

sys.path.insert(0, str(ROOT))
from go_ppi_domain import fusion_confirm as fc  # noqa: E402

an = fc.load_script_module("scripts/go_ppi_fusion_confirm/analyze.py", "an_go")
ARMS = ["AZ-X", "AZ-S", "GZ-P"]
METRICS = fc.METRICS        # pooled, hard, easy, g1g0, ap, rr, ndcg10, p10
GROUPS = ["A/all"] + [f"B/fold_{k}" for k in range(5)] + ["huri/all"]
PINS = ROOT / "results/go_ppi_fusion_confirm/pins_r3.json"
REF = ROOT / "results/go_ppi_fusion_confirm/analysis.json"
COHORTS = {"A": "goppi_published", "Bclean": "goppi_disjoint", "huri": "goppi_huri"}
# Paper Table II MPNet text-only levels (3 dp; trained = mean over trained heads, point values only)
TRAINED_POOLED = {"A": 0.841, "Bclean": 0.862, "huri": 0.575}
TABLE2_ZS = {"A": {"pooled": 0.830, "ap": 0.646, "ndcg10": 0.768}, "Bclean": {"pooled": 0.849, "ap": 0.672, "ndcg10": 0.778},
             "huri": {"pooled": 0.580, "ap": 0.338, "ndcg10": 0.448}}
BASELINES = {
    "mpnet": {"name": "all-mpnet-base-v2 zero-shot (stored scores; reproduction)", "models": ["mpnet"], "score": "cosine",
              "input": "masked protein view"},
    "spubmedbert": {"name": "S-PubMedBert-MS-MARCO, zero-shot", "models": ["spubmedbert"], "score": "cosine",
                    "input": "masked protein view"},
    "medcpt": {"name": "MedCPT article encoder, zero-shot", "models": ["medcpt_article"],
               "score": "dot product of [CLS] vectors", "input": "masked protein view as [gene symbol, rest]"},
    "bm25": {"name": "Okapi BM25 (k1 0.9, b 0.4) on protein views", "models": [], "score": "BM25 (query = anchor view, "
             "document = partner view; IDF and avgdl over the 15,155 per-protein views)", "input": "masked protein view"},
    "esm2_150m": {"name": "ESM-2 150M sequence embedding, zero-shot", "models": ["esm2_150m"], "score": "cosine",
                  "input": "STRING v12 sequence, 1,022-residue truncation"},
    "esm2_35m": {"name": "ESM-2 35M sequence embedding, zero-shot", "models": ["esm2_35m"], "score": "cosine",
                 "input": "STRING v12 sequence, 1,022-residue truncation"},
}


def stored(g: str):
    d = GOPPI_IN / "scores" / g
    sel = json.loads((d / "selected_w.json").read_text())
    with np.load(d / "zeroshot.npz", allow_pickle=False) as z:
        text = {k: z[k] for k in z.files}
    phis = {}
    for f in sel["files"]:
        with np.load(d / f"phis_{f}.npz", allow_pickle=False) as z:
            phis[f] = {"anchors": z["anchors"].astype(str), "partners": z["partners"].astype(str)}
    return sel, text, phis


# --------------------------------------------------------------------------- per-protein scorers
class Scorer:
    def __init__(self, baseline):
        self.baseline = baseline
        if baseline == "mpnet":
            return
        if baseline == "bm25":
            import bm25
            views = TX.protein_views()
            keys = sorted(views)
            t0 = time.time()
            self.bm = bm25.BM25([views[k] for k in keys])
            import scipy.sparse as sp
            from collections import Counter
            rows, cols, vals = [], [], []
            for i, k in enumerate(keys):      # query term counts (sparse form of bm25.query_vector)
                for w, n in Counter(t for t in bm25.tokenize(views[k]) if t in self.bm.vocab).items():
                    rows.append(i); cols.append(self.bm.vocab[w]); vals.append(float(n))
            self.Q = sp.csr_matrix((vals, (rows, cols)), shape=(len(keys), len(self.bm.vocab)))
            self.pos = {k: i for i, k in enumerate(keys)}
            self.info = {"spec": bm25.SPEC, "N": self.bm.N, "vocab": len(self.bm.vocab), "avgdl": self.bm.avgdl,
                         "seconds": round(time.time() - t0, 1)}
            return
        d = EMB / f"{baseline}_goppi" / "proteins"
        keys = (d / "keys.txt").read_text().split("\n")[:-1]
        E = np.load(d / "embeddings.npy").astype(np.float64)
        if baseline != "medcpt":
            E = E / np.linalg.norm(E, axis=1, keepdims=True)
        self.E, self.pos = E, {k: i for i, k in enumerate(keys)}
        self.info = json.loads((d / "info.json").read_text())

    def __call__(self, anchors, partners):
        if self.baseline == "bm25":
            ai = [self.pos[x] for x in anchors]
            pi = [self.pos[x] for x in partners]
            return np.asarray(self.bm.W[pi].multiply(self.Q[ai]).sum(axis=1), dtype=np.float64).ravel()
        a = self.E[[self.pos[x] for x in anchors]]
        b = self.E[[self.pos[x] for x in partners]]
        return np.einsum("ij,ij->i", a, b)


# --------------------------------------------------------------------------- identity check (f.2 item 3)
def identity_check() -> Dict[str, Any]:
    """Every protein of every stored pair has sha256(per-protein view) in the masked MPNet chunks, and the
    cosine rebuilt from them (fc.zero_shot_scores arithmetic) equals the stored zero-shot text ≤ 1e-6."""
    views = TX.protein_views()
    chunks = fc.load_chunks(GOPPI_IN / "mpnet_masked_chunks")
    out, worst, missing = {}, 0.0, set()
    for g in GROUPS:
        sel, text, phis = stored(g)
        for f in sel["files"]:
            a, p = phis[f]["anchors"], phis[f]["partners"]
            prots = sorted(set(a) | set(p))
            vec = {}
            for x in prots:
                h = fc.text_sha256(views[x]) if x in views else None
                if h is None or h not in chunks:
                    missing.add(x)
                    continue
                v = chunks[h].astype(np.float32)
                vec[x] = v / np.linalg.norm(v)
            if missing:
                continue
            s = np.sum(np.stack([vec[x] for x in a]) * np.stack([vec[x] for x in p]), axis=1).astype(np.float64)
            diff = float(np.max(np.abs(s - text[f"{f}_text"])))
            worst = max(worst, diff)
            out[f"{g}/{f}"] = {"pairs": len(a), "proteins": len(prots), "max_abs_diff": diff}
    return {"pass": not missing and worst <= 1e-6, "max_abs_diff": worst, "missing": sorted(missing)[:20],
            "n_missing": len(missing), "files": out}


# --------------------------------------------------------------------------- score tree (d.4)
def build_tree(tree: Path, scorer) -> Dict[str, Any]:
    info = {}
    for g in GROUPS:
        sel, text, phis = stored(g)
        gd = tree / g
        gd.mkdir(parents=True, exist_ok=True)
        new = {}
        for f in sel["files"]:
            link = gd / f"phis_{f}.npz"
            if not link.exists():
                link.symlink_to(GOPPI_IN / "scores" / g / f"phis_{f}.npz")
            if scorer.baseline == "mpnet":
                t = np.asarray(text[f"{f}_text"], dtype=np.float64)
            else:
                t = np.asarray(scorer(phis[f]["anchors"], phis[f]["partners"]), dtype=np.float64)
            if t.shape != text[f"{f}_text"].shape or not np.isfinite(t).all():
                raise SystemExit(f"bad scores {g} {f}")
            new[f"{f}_text"] = t
        np.savez(gd / "zeroshot.npz", **new)
        meta = {"files": sel["files"], "models": {"zeroshot": {"kind": "zeroshot", "arms": {}}},
                "post_hoc": True, "label": POST_HOC_LABEL}
        write_json(gd / "selected_w.json", meta)
        info[g] = {"text_sha256": {k: sha256_arr(v) for k, v in new.items()},
                   "ties": {k: ties(v, phis[k[:-5]]["anchors"]) for k, v in new.items()}}
    return info


def ties(s, q) -> int:
    order = np.argsort(q, kind="stable")
    qs, ss = q[order], s[order]
    tot = 0
    for u in np.unique(qs):
        m = qs == u
        tot += int(m.sum()) - len(np.unique(ss[m]))
    return tot


# --------------------------------------------------------------------------- smoke (f.2 item 5)
def smoke(scorer) -> Dict[str, bool]:
    """Integrity only on the first 3 cohort-A validation anchors (np.unique order); no metric is kept."""
    sel, text, phis = stored("A/all")
    a = phis["validation"]["anchors"]
    first = np.unique(a)[:3]
    m = np.isin(a, first)
    if scorer.baseline == "mpnet":
        t = text["validation_text"][m]
    else:
        t = np.asarray(scorer(a[m], phis["validation"]["partners"][m]), dtype=np.float64)
    with np.load(GOPPI_IN / "scores/A/all/phis_validation.npz") as z:
        phi, grades = z["phi_X"][m], z["grades"][m]
    checks = {"finite": bool(np.isfinite(t).all()), "length_equals_stored": len(t) == int(m.sum()),
              "not_constant_within_query": all(len(np.unique(t[a[m] == x])) > 1 for x in first)}
    ai = fc.AnchorIndex(a[m], grades)
    st = fc.fit_arm("AZ-X", {"text": t, "phi": {"X": phi}, "grades": grades, "queries": ai.queries, "ai": ai})
    checks["selected_w_in_grid"] = st["w"] in fc.WEIGHT_GRID
    del st, t
    checks["pass"] = all(checks.values())
    return checks


# --------------------------------------------------------------------------- analysis
def analyse(tree: Path, pins) -> Dict[str, Any]:
    a = pins["analysis"]
    B = a["B"]
    stA = json.loads((GOPPI_IN / "scores/A/all/selected_w.json").read_text())
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in stA["models"]]
    fractions = [int(n.split("_")[0][1:]) for n in trained]
    out: Dict[str, Any] = {}
    GA = an.Group(tree / "A" / "all")
    DA, sA, tA = an.model_deltas(GA.view("validation", "zeroshot"), GA.view("test", "zeroshot"), ARMS, None)
    dA = fc.Draws(a["rng"]["A"], len(trained), len(GA.ai["test"].anchors), B, strata=fractions,
                  extra_models=len(pins["published_checkpoints"]))
    out["A"] = {"D": an.stack([DA]), "T": tA, "draws": dA.zero_shot(), "weights": {"A/all": sA},
                "anchors": GA.ai["test"].anchors, "n_trained_draw": len(trained)}
    cb = {"folds": {}}
    wB = {}
    for k in range(5):
        G = an.Group(tree / "B" / f"fold_{k}")
        D, s, t = an.model_deltas(G.view("validation", "zeroshot"), G.view("test", "zeroshot"), ARMS, None)
        cb["folds"][k] = {"per_model": {"zeroshot": {**D, "TEXT": t}}, "anchors": G.ai["test"].anchors}
        wB[f"B/fold_{k}"] = s
    DBz, anchors_Bz = an.b_matrix(cb, ["zeroshot"], [0, 1, 2, 3, 4])
    bclean = set(pins["derived"]["bclean"]["anchors"])
    cols = np.asarray([i for i, x in enumerate(anchors_Bz) if x in bclean], dtype=int)
    TB = DBz.pop("TEXT")
    dBc = fc.Draws(a["rng"]["Bclean"], len(pins["cohortB"]["seeds"]), len(cols), B)
    out["Bclean"] = {"D": {n: {m: v[:, cols] for m, v in mets.items()} for n, mets in DBz.items()},
                     "T": {m: v[0, cols] for m, v in TB.items()}, "draws": dBc.zero_shot(), "weights": wB,
                     "anchors": anchors_Bz[cols], "n_trained_draw": len(pins["cohortB"]["seeds"])}
    H = an.Group(tree / "huri" / "all")
    DH, sH, tH = an.model_deltas(GA.view("validation", "zeroshot"), H.view("test", "zeroshot"), ARMS, None)
    dH = fc.Draws(a["rng"]["huri"], len(trained), len(H.ai["test"].anchors), B)
    out["huri"] = {"D": an.stack([DH]), "T": tH, "draws": dH.zero_shot(), "weights": {"huri/all (weights from A validation)": sH},
                   "anchors": H.ai["test"].anchors, "n_trained_draw": len(trained)}
    for c in out.values():
        c["block"] = an.cohort_block({}, c["D"], c["draws"], c["draws"], a)["zeroshot"]
    return out


def level(x) -> float:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.mean())


def summary_block(new, ref, c) -> Dict[str, Any]:
    r = new[c]
    est = r["block"]["estimates"]
    met = {}
    for m in METRICS:
        L = (r["T"][m] - ref[c]["T"][m])[None]
        G = r["D"]["AZ-X"][m] - ref[c]["D"]["AZ-X"][m]
        fused = r["T"][m] + r["D"]["AZ-X"][m][0]
        met[m] = {"text": level(r["T"][m]), "fused": level(fused), "delta": strip_T(est["AZ-X"][m]),
                  "text_minus_mpnet": strip_T(fc.summarize(L, r["draws"])),
                  "delta_minus_mpnet_delta": strip_T(fc.summarize(G, r["draws"])),
                  "mpnet_text": level(ref[c]["T"][m]), "mpnet_delta": strip_T(ref[c]["block"]["estimates"]["AZ-X"][m])}
        d = met[m]["delta"]
        met[m]["fused_minus_text_ci95_excludes_zero"] = bool(d["ci95"][0] > 0 or d["ci95"][1] < 0)
    labels = {m: rules.reading_label(met[m]["delta"], met[m]["delta_minus_mpnet_delta"]) for m in ("pooled", "ap", "hard")}
    tier = rules.strength_tier(met["pooled"]["text_minus_mpnet"], met["pooled"]["text"], TRAINED_POOLED[c])
    controls = {n: {m: strip_T(s) for m, s in est[n].items()} for n in est if n != "AZ-X"}
    w = {g: {arm: st["w"] for arm, st in s.items()} for g, s in r["weights"].items()}
    machinery = {k: v for k, v in r["block"].items() if k != "estimates"}
    return {"metrics": met, "reading_rule": labels, "strength_tier": tier,
            "trained_mpnet_text_pooled_reference": TRAINED_POOLED[c],
            "trained_reference_note": "paper Table II trained-head text pooled AUC (3 dp point value; per-model arrays not stored)",
            "controls": controls, "selected_w": w, "n_anchors": int(len(r["anchors"])),
            "protocol_machinery_not_used_for_decisions": strip_T(machinery)}


# --------------------------------------------------------------------------- reproduction gate
def reproduction(res) -> Dict[str, Any]:
    ref = json.loads(REF.read_text())
    worst, n, ndef_ok, pt = 0.0, 0, True, 0.0
    for c in COHORTS:
        st = ref["cohorts"][c]["zeroshot"]["estimates"]
        for arm, mets in res[c]["block"]["estimates"].items():
            for m, s in mets.items():
                t = st[arm][m]
                for k in ("point", "p"):
                    worst = max(worst, abs(s[k] - t[k])); n += 1
                pt = max(pt, abs(s["point"] - t["point"]))
                ndef_ok &= s["n_defined"] == t["n_defined"]
                for k in ("ci95", "ci90", "ci975", "ci9833"):
                    for x, z in zip(s[k], t[k]):
                        worst = max(worst, abs(x - z)); n += 1
    # weights vs stored selected_w.json (zero-shot model); HuRI uses cohort-A weights
    w_cmp = []
    for c in COHORTS:
        for g, sts in res[c]["weights"].items():
            gg = "A/all" if g.startswith("huri") else g
            rec = json.loads((GOPPI_IN / "scores" / gg / "selected_w.json").read_text())["models"]["zeroshot"]["arms"]
            for arm, s in sts.items():
                w_cmp.append(rec[arm]["w"] == s["w"])
    w_ok = all(w_cmp)
    lv = {c: {m: level(res[c]["T"][m]) for m in ("pooled", "ap", "ndcg10")} for c in COHORTS}
    t2 = [{"cohort": c, "metric": m, "unrounded": lv[c][m], "table_ii": v, "match_3dp": round(lv[c][m], 3) == v}
          for c, d in TABLE2_ZS.items() for m, v in d.items()]
    passed = (worst <= 1e-12 and w_ok) or (w_ok and ndef_ok and pt == 0.0 and worst <= 1e-9)
    return {"pass": bool(passed), "max_abs_diff": worst, "values_compared": n, "weights_equal_stored": w_ok,
            "weights_compared": len(w_cmp), "n_defined_equal": ndef_ok, "max_point_diff": pt,
            "tolerance": "1e-12 (fallback: w, points and n_defined exact, CI ≤ 1e-9)",
            "text_levels_vs_table_ii": t2, "reference": str(REF), "reference_sha256": sha256_file(REF),
            "example_bclean_azx_pooled": strip_T(res["Bclean"]["block"]["estimates"]["AZ-X"]["pooled"])}


# --------------------------------------------------------------------------- main
def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True, choices=list(BASELINES))
    ap.add_argument("--rerun-reason", default=None)
    args = ap.parse_args()
    t0 = time.time()
    pins = json.loads(PINS.read_text())
    bl = args.baseline
    mp_dir = OUT / "mpnet_reproduction" / "goppi"
    if bl == "mpnet":
        ident = identity_check()
        print(json.dumps({k: v for k, v in ident.items() if k != "files"}, indent=2), flush=True)
        if not ident["pass"]:
            raise SystemExit("protein text identity check failed")
        mp_info = build_tree(mp_dir / "scores", Scorer("mpnet"))
        sm = smoke(Scorer("mpnet"))
    ref = analyse(mp_dir / "scores", pins)
    if bl == "mpnet":
        gate = reproduction(ref)
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": "mpnet", "gate": gate, "identity_check": ident,
               "smoke": sm, "cohorts": {c: summary_block(ref, ref, c) for c in COHORTS}, "tree": mp_info,
               "created_utc": utc(), "seconds": round(time.time() - t0, 1),
               "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv)}
        write_json(mp_dir / "analysis.json", fc.json_safe(res))
        print(json.dumps({k: v for k, v in gate.items()}, indent=2))
        if not gate["pass"]:
            raise SystemExit("REPRODUCTION GATE FAILED")
        return
    gf = mp_dir / "analysis.json"
    if not gf.exists() or not json.loads(gf.read_text())["gate"]["pass"]:
        raise SystemExit("reproduction gate has not passed; refusing to evaluate a new baseline")
    tree_root = OUT / f"{bl}_goppi_scores"
    dirs = {c: OUT / f"{bl}_{slug}" for c, slug in COHORTS.items()}
    reruns = []
    for d in dirs.values():
        if (d / "analysis.json").exists():
            if not args.rerun_reason:
                raise SystemExit(f"{d}/analysis.json exists: test already evaluated; pass --rerun-reason")
            reruns = json.loads((d / "run_info.json").read_text()).get("reruns", [])
    if args.rerun_reason:
        reruns.append({"utc": utc(), "reason": args.rerun_reason})
    a = pins["analysis"]
    scorer = Scorer(bl)
    info: Dict[str, Any] = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": bl, "description": BASELINES[bl]["name"],
                            "score_function": BASELINES[bl]["score"], "input": BASELINES[bl]["input"],
                            "models": {k: {"repo": MODELS[k][0], "revision": MODELS[k][1]} for k in BASELINES[bl]["models"]},
                            "command": " ".join(["PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1",
                                                 sys.executable] + sys.argv),
                            "seeds": {"bootstrap_rng": {c: a["rng"][c] for c in COHORTS}, "B": a["B"],
                                      "draws": "fc.Draws(seed, n_trained, n_anchors, B[, strata, extra_models]).zero_shot(), "
                                               "as an.main (A: 19 trained + 15 published; Bclean: 3; HuRI: 19)"},
                            "libs": lib_versions(), "started_utc": utc(), "reruns": reruns,
                            "embeddings": {"proteins": scorer.info},
                            "inputs": {"pins_r3_sha256": sha256_file(PINS), "proteins_jsonl_sha256": sha256_file(TX.PROTEINS),
                                       "stored_zeroshot_npz_sha256": {g: sha256_file(GOPPI_IN / "scores" / g / "zeroshot.npz") for g in GROUPS}}}
    if bl.startswith("esm2"):
        info["esm_timing"] = json.loads((EMB / f"{bl}_goppi" / "timing.json").read_text())
        info["string_fasta_sha256"] = sha256_file(TX.FASTA)
    info["smoke"] = smoke(scorer)
    if not info["smoke"]["pass"]:
        raise SystemExit(f"smoke failed {info['smoke']}")
    info["tree"] = build_tree(tree_root, scorer)
    info["tree_dir"] = str(tree_root)
    info["scoring_done_utc"] = utc()
    new = analyse(tree_root, pins)          # single test evaluation per baseline × cohort
    import report
    for c, slug in COHORTS.items():
        blk = summary_block(new, ref, c)
        res = {"post_hoc": True, "label": POST_HOC_LABEL, "baseline": bl, "description": BASELINES[bl]["name"],
               "cohort": slug, "domain": "proteins (GO/PPI)", "ontology": "GO biological process (exact pruned term Jaccard φ = X)",
               "fusion": "AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)"
                         + ("; HuRI uses the cohort-A validation weight" if c == "huri" else ""),
               "bootstrap": "query-level (anchors), B = 2000, the paper's seeds and draw positions",
               "created_utc": utc(), **blk}
        ri = dict(info)
        ri["finished_utc"] = utc()
        ri["seconds"] = round(time.time() - t0, 1)
        d = dirs[c]
        d.mkdir(parents=True, exist_ok=True)
        link = d / "scores"
        if not link.exists():
            link.symlink_to(tree_root)
        write_json(d / "analysis.json", fc.json_safe(res))
        write_json(d / "run_info.json", fc.json_safe(ri))
        (d / "report.md").write_text(report.render(res, ri), encoding="utf-8")
        print(f"{slug}: text pooled {res['metrics']['pooled']['text']:.4f} Δ {res['metrics']['pooled']['delta']['point']:+.4f} "
              f"{res['metrics']['pooled']['delta']['ci95']} labels {res['reading_rule']} tier {res['strength_tier']}", flush=True)


if __name__ == "__main__":
    main()
