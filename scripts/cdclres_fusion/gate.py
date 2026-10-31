#!/usr/bin/env python3
"""Reproduction gates before any test scoring (plan §6): G1 (primary), G2, G2b, G3a, G3b, G3c.
Validation data and stored arrays only. Trials and proteins run in separate processes
(``--domain``); ``--merge`` writes results/cdclres_fusion/gate.json and _gate/gate.{json,md}.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (APUB_DIR, GATE_DIR, GO_ANALYSIS_REF, GO_STORED_A, OUT, POST_HOC_LABEL, RANK_EXTRA_REF,  # noqa: E402
                    ROOT, SEEDS, TRIALS_ANALYSIS_REF, TRIALS_ARMS, TRIALS_TRAINED_TREE, env_ok,
                    eval_code_hashes, meta_dir, read_json, run_name, sha256_file, utc, write_json)

TOL_G1 = 1e-4


def trials_gates():
    import trials_lib as TL
    from sklearn.metrics import roc_auc_score
    fc, an = TL.fc, TL.an
    pins = TL.pins()
    out = {}
    # ---- G1: stored validation global AUC of every trial checkpoint (randwin s13 first)
    import fresh_encode as FE
    prep = TL.prepared(pins)
    val = prep["validation"]                        # the paper's path (frozen cache, max_seq_length 512)
    fresh = FE.load("trials_validation", "cpu")      # the stored evaluation's path (fresh encode, 384)
    if not np.array_equal(fresh["grades"], val["grades"]):
        raise SystemExit("fresh validation grades differ from the prepared file")
    counts = {int(g): int((val["grades"] == g).sum()) for g in (0, 1, 2)}
    rows, worst, worst_paper = [], 0.0, 0.0
    order = [("randwin", 13)] + [(a, s) for a in TRIALS_ARMS for s in SEEDS if (a, s) != ("randwin", 13)]
    y = (val["grades"] == 2).astype(int)
    for arm, s in order:
        st = read_json(meta_dir("trials", arm, s) / "eval_validation2021/phase1_evaluation_results.json")
        t = TL.text(fresh, arm, s)
        auc = float(roc_auc_score(y, t))
        auc_paper = float(roc_auc_score(y, TL.text(val, arm, s)))
        d = abs(auc - st["metrics"]["auc_roc"])
        worst = max(worst, d)
        worst_paper = max(worst_paper, abs(auc_paper - st["metrics"]["auc_roc"]))
        pc = st["per_grade"]["counts"]
        rows.append({"run": run_name("trials", arm, s), "stored": st["metrics"]["auc_roc"], "reproduced": auc,
                     "abs_diff": d, "paper_path_auc_diagnostic": auc_paper, "stored_dataset_size": st["dataset_size"],
                     "counts_equal": st["dataset_size"] == len(t) and
                     (pc["eligible"], pc["ineligible"], pc["not_relevant"]) == (counts[2], counts[1], counts[0])})
    out["G1"] = {"what": "validation global AUC (grade 2 vs rest, 3,108 pairs) of best_checkpoint.pt via epf.text_scores "
                         "and sklearn roc_auc_score, on a fresh CPU MPNet encode of the validation texts at "
                         "SentenceTransformer's default max_seq_length 384, i.e. the embedding source of the stored "
                         "number (run_phase1_embedding_evaluation.py encodes afresh)",
                 "target": rows[0]["stored"], "reproduced": rows[0]["reproduced"], "abs_diff": rows[0]["abs_diff"],
                 "source": str(meta_dir("trials", "randwin", 13).relative_to(ROOT) /
                               "eval_validation2021/phase1_evaluation_results.json") + " metrics.auc_roc",
                 "tolerance": TOL_G1, "max_abs_diff_all_35": worst, "validation_counts": counts,
                 "fresh_encode": read_json(FE.DIR / "trials_validation_cpu.json"),
                 "paper_path_diagnostic": {
                     "note": "the paper's scoring path (frozen text cache) differs from the stored number because the "
                             "cache was encoded at max_seq_length 512: for 1,331 of the 3,055 validation texts (all longer "
                             "than 384 tokens) the cached vector has cosine < 0.999 with the 384-token encode (minimum "
                             "0.888); re-encoding 20 of them at 512 gives cosine 1.000 with the cache. The decomposition heads were trained on "
                             "this cache (27,631 entries, as the training log's cache check), so test scoring keeps "
                             "the paper's path",
                     "embedding_sources": val["embedding_sources"], "max_abs_diff_all_35": worst_paper},
                 "runs": rows,
                 "passed": bool(worst <= TOL_G1 and all(r["counts_equal"] for r in rows))}
    print(f"G1 randwin s13 {rows[0]['reproduced']!r} vs {rows[0]['stored']!r}; max |Δ| over 35 = {worst:.2e} "
          f"(paper path {worst_paper:.2e})", flush=True)
    del prep, val, fresh
    # ---- G3a: P104 (2022 trained primary Δ pooled) from the stored 19-model tree
    a = pins["analysis"]
    c22 = an.assemble_2022(TRIALS_TRAINED_TREE, a["weight_grid"])
    D = an.D_2022(c22, c22["trained"])
    C19, P = fc.draw_indices(np.random.default_rng(a["rng"]["2022"]), len(c22["trained"]), len(c22["patients"]), a["B"])
    s = fc.summarize(D["primary"]["pooled"], C19, P)
    ref = read_json(TRIALS_ANALYSIS_REF)["cohorts"]["2022"]["trained"]["primary"]["pooled"]
    diffs = [abs(s["point"] - ref["point"])] + [abs(x - y) for x, y in zip(s["ci95"], ref["ci95"])]
    out["G3a"] = {"what": "TREC-CT 2022 trained primary Δ pooled AUC (P104) via an.assemble_2022 + C19,P + fc.summarize",
                  "target": {"point": ref["point"], "ci95": ref["ci95"]},
                  "reproduced": {"point": s["point"], "ci95": s["ci95"]}, "abs_diff": max(diffs),
                  "source": f"{TRIALS_ANALYSIS_REF.relative_to(ROOT)} cohorts/2022/trained/primary/pooled "
                            f"(sha256 {sha256_file(TRIALS_ANALYSIS_REF)})",
                  "tolerance": 1e-12, "passed": bool(max(diffs) <= 1e-12)}
    # ---- G3c: trained text-only pooled level, the levels path
    sel, data = an.load_group(TRIALS_TRAINED_TREE / "2022" / "all")
    T = np.stack([TL.text_levels(data[n], c22["patients"], sel["models"][n]["variants"]["hierarchy"]["global_z"]["w"])[0]["pooled"]
                  for n in c22["trained"]])
    lv = fc.point_stat(T)
    tgt = read_json(RANK_EXTRA_REF)["2022"]["trained"]["pooled"]["text"]
    out["G3c"] = {"what": "TREC-CT 2022 trained (19 models) text-only pooled AUC level via ppm(zapply(test_text, "
                          "zstats(validation_text))) and fc.point_stat",
                  "target": tgt, "reproduced": lv, "abs_diff": abs(lv - tgt),
                  "source": f"{RANK_EXTRA_REF.relative_to(ROOT)} 2022/trained/pooled/text", "tolerance": 1e-12,
                  "passed": bool(abs(lv - tgt) <= 1e-12)}
    print(f"G3a |Δ| {out['G3a']['abs_diff']:.1e}; G3c {lv!r} vs {tgt!r}", flush=True)
    return out


def protein_gates():
    import prot_lib as PL
    fc, an = PL.fc, PL.an
    pins = PL.pins()
    out = {}
    pp = PL.Prepared(pins)
    # ---- G2: A-pub f100_s13 validation text and its AZ-X w
    row = next(r for r in pins["published_checkpoints"] if (r["fraction"], r["seed"]) == (100, 13))
    sha = sha256_file(ROOT / row["path"])
    vt = fc.text_scores(pp.files["validation"], ROOT / row["path"], pp.ctx.config)
    G = an.Group(APUB_DIR)
    stored = G.text["f100_s13"]["validation_text"]
    v = G.view("validation", "f100_s13")
    v["text"] = vt
    w = fc.fit_arm("AZ-X", v)["w"]
    w_rec = G.meta["models"]["f100_s13"]["arms"]["AZ-X"]["w"]
    d = float(np.max(np.abs(vt - stored)))
    with np.load(GO_STORED_A / "phis_validation.npz") as za, np.load(APUB_DIR / "phis_validation.npz") as zp:
        phix_v = bool(np.array_equal(za["phi_X"], zp["phi_X"]))
    with np.load(GO_STORED_A / "phis_test.npz") as za, np.load(APUB_DIR / "phis_test.npz") as zp:
        phix_t = bool(np.array_equal(za["phi_X"], zp["phi_X"]))
    out["G2"] = {"what": "A-pub f100_s13 validation_text recomputed from the local published checkpoint via "
                         "published_prepared + fc.text_scores; AZ-X w via fc.fit_arm",
                 "target": {"validation_text_sha256": None, "w": w_rec}, "reproduced": {"w": w},
                 "abs_diff": d, "checkpoint_sha256": sha, "checkpoint_sha256_pinned": row["sha256"],
                 "phi_X_equal_A_all_vs_apub": {"validation": phix_v, "test": phix_t},
                 "source": "HF-data results/go_ppi_fusion_confirm/scores/apub/all/f100_s13.npz validation_text; "
                           "selected_w.json models.f100_s13.arms.AZ-X.w",
                 "tolerance": 1e-6,
                 "passed": bool(d <= 1e-6 and w == w_rec and sha == row["sha256"] and phix_v and phix_t)}
    # ---- G2b: per-protein lookup path vs prepared-file path on published validation (randwin s13)
    p = pp.files["validation"]
    t1 = pp.text("validation", "randwin", 13)
    vecs = pp.protein_vectors("validation")
    t2 = PL.lookup_scores(vecs, list(p["anchors"]), list(p["partners"]), "randwin", 13, pp.ctx.config)
    d2 = float(np.max(np.abs(t1 - t2)))
    out["G2b"] = {"what": "published validation pairs scored by go_ppi_randwin_f100_s13 via per-protein embedding lookup "
                          "vs fc.text_scores(published_prepared(validation))",
                  "target": "prepared-file path scores (same run)", "reproduced": "lookup path scores",
                  "abs_diff": d2, "n_pairs": int(len(t1)), "tolerance": 1e-6, "passed": bool(d2 <= 1e-6),
                  "source": "computed in this run"}
    # ---- G3b: A-pub AZ-X Δ pooled with the paper's cohort-A draws
    a = pins["analysis"]
    stA = read_json(GO_STORED_A / "selected_w.json")
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in stA["models"]]
    fractions = [int(n.split("_")[0][1:]) for n in trained]
    dA = fc.Draws(a["rng"]["A"], len(trained), len(G.ai["test"].anchors), a["B"], strata=fractions,
                  extra_models=len(pins["published_checkpoints"]))
    pub = [f"f{r['fraction']}_s{r['seed']}" for r in pins["published_checkpoints"]]
    per = [an.model_deltas(G.view("validation", m), G.view("test", m), ["AZ-X", "GZ-P"], G.meta["models"][m]["arms"])[0]
           for m in pub]
    DP = an.stack(per)
    s = fc.summarize(DP["AZ-X"]["pooled"], dA.with_models(dA.C_extra, len(pub)))
    ref = read_json(GO_ANALYSIS_REF)["sensitivities"]["A-pub (15 published checkpoints, descriptive)"]["estimates"]["AZ-X"]["pooled"]
    diffs = [abs(s["point"] - ref["point"])] + [abs(x - y) for x, y in zip(s["ci95"], ref["ci95"])]
    out["G3b"] = {"what": "A-pub AZ-X Δ pooled AUC via an.Group, an.model_deltas, dA.with_models(dA.C_extra, 15)",
                  "target": {"point": ref["point"], "ci95": ref["ci95"], "n_defined": ref["n_defined"]},
                  "reproduced": {"point": s["point"], "ci95": s["ci95"], "n_defined": s["n_defined"]},
                  "abs_diff": max(diffs), "tolerance": 1e-12,
                  "source": f"{GO_ANALYSIS_REF.relative_to(ROOT)} sensitivities['A-pub (15 published checkpoints, "
                            f"descriptive)'].estimates['AZ-X'].pooled (sha256 {sha256_file(GO_ANALYSIS_REF)})",
                  "passed": bool(max(diffs) <= 1e-12 and s["n_defined"] == ref["n_defined"])}
    print(f"G2 |Δ| {d:.1e} w {w}/{w_rec}; G2b |Δ| {d2:.1e}; G3b |Δ| {max(diffs):.1e}", flush=True)
    return out


def merge():
    tr, pr = read_json(GATE_DIR / "trials.json"), read_json(GATE_DIR / "proteins.json")
    gates = {**tr["gates"], **pr["gates"]}
    order = ["G1", "G2", "G2b", "G3a", "G3b", "G3c"]
    passed = all(gates[g]["passed"] for g in order)
    g1 = gates["G1"]
    res = {"passed": bool(passed), "target": g1["target"], "source": g1["source"], "reproduced": g1["reproduced"],
           "abs_diff": g1["abs_diff"], "primary_gate": "G1", "tolerance": g1["tolerance"],
           "all_gates_passed": {g: gates[g]["passed"] for g in order},
           "post_hoc": True, "label": POST_HOC_LABEL, "created_utc": utc(),
           "seconds": {"trials": tr["seconds"], "proteins": pr["seconds"]}, "eval_code_sha256": eval_code_hashes()}
    write_json(OUT / "gate.json", res)
    write_json(GATE_DIR / "gate.json", {**res, "gates": gates})
    L = ["# Reproduction gates (POST HOC study)", "", f"Overall: **{'PASSED' if passed else 'FAILED'}**", "",
         "| gate | target | reproduced | abs diff | tolerance | passed |", "|---|---|---|---|---|---|"]
    for g in order:
        x = gates[g]
        L.append(f"| {g} | {x['target']} | {x['reproduced']} | {x['abs_diff']:.3e} | {x['tolerance']} | {x['passed']} |")
    L += ["", f"G1 max |Δ| over all 35 trial checkpoints: {g1['max_abs_diff_all_35']:.3e}", ""]
    (GATE_DIR / "gate.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"gate {'PASSED' if passed else 'FAILED'}: {res['all_gates_passed']}")
    if not passed:
        raise SystemExit(2)


def main():
    env_ok()
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["trials", "proteins"])
    ap.add_argument("--merge", action="store_true")
    args = ap.parse_args()
    if args.merge:
        return merge()
    if args.domain is None:
        for d in ("trials", "proteins"):
            subprocess.run([sys.executable, __file__, "--domain", d], check=True)
        return merge()
    t0 = time.time()
    gates = trials_gates() if args.domain == "trials" else protein_gates()
    write_json(GATE_DIR / f"{args.domain}.json", {"gates": gates, "seconds": round(time.time() - t0, 1), "utc": utc(),
                                                 "command": " ".join(["PYTHONHASHSEED=0", sys.executable] + sys.argv)})


if __name__ == "__main__":
    main()
