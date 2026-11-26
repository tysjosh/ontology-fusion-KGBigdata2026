"""Camera-ready reviewer request (R1): a STRING-labelled cohort built like the HuRI cohort.

POST HOC, reviewer-requested; descriptive. The plan, fixed before running, is
results/additional_experiments/plan_exp19_string_huri_built.md.

The study's HuRI cohort builder is run with one change: grade 2 is an established STRING
interaction instead of a HuRI interaction. Scored exactly as the HuRI cohort.

Usage:
    PYTHONHASHSEED=0 .venv/bin/python scripts/additional_experiments/proteins_string_huri_built.py \
        --out results/additional_experiments/proteins_string_huri_built
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Sequence, Set, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from go_ppi_domain import fusion_confirm as fc  # noqa: E402

LABEL = "POST HOC: reviewer-requested STRING-labelled cohort built like the HuRI cohort; descriptive"
GO = ROOT / "results/additional_experiments/_inputs/goppi_confirm/results/go_ppi_fusion_confirm"
HURI_STORED = ROOT / "results/additional_experiments/_inputs/goppi_confirm/preprocess/go_ppi_fusion_confirm/huri/test.jsonl"
PINS = ROOT / "results/go_ppi_fusion_confirm/pins_r3.json"
CONF = ROOT / "results/go_ppi_fusion_confirm/analysis.json"
CHUNKS = ROOT / "results/go_ppi_fusion_confirm/prepared_embeddings/go_ppi_masked"
ARM = "AZ-X"
OUT_METRICS = ("pooled", "hard", "easy", "ap", "ndcg10")
RNG_NEW = [31415, 19]

an = fc.load_script_module("scripts/go_ppi_fusion_confirm/analyze.py", "an_go")
sc = fc.load_script_module("scripts/go_ppi_fusion_confirm/score.py", "score_go")


def build_rows(proteins, pairs, partition, edges, string_nbrs, closure_size, seed=fc.FOLD_SEED, n_neg=20,
               max_draws=200, pos_adj: Optional[Mapping[str, Set[str]]] = None, tag="huri"):
    """``fc.build_huri_rows`` line for line, with an optional positive graph ``pos_adj``.
    With ``pos_adj=None`` and ``tag="huri"`` it is the study builder (gate 1)."""
    from go_ppi_domain.data_splitter import _build_record, _slot
    adj = collections.defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    observed = sorted(adj)
    deg_bin = fc.decile_bins(observed, [len(adj[g]) for g in observed])
    ann_bin = fc.decile_bins(observed, [closure_size.get(g, 0) for g in observed])
    cells = collections.defaultdict(list)
    for g in observed:
        if g in partition:
            cells[(deg_bin[g], ann_bin[g])].append(g)
    weak = collections.defaultdict(set)
    for pr in pairs:
        if int(pr["grade"]) == 1:
            weak[pr["anchor_id"]].add(pr["partner_id"])
    P = adj if pos_adj is None else pos_adj
    obs = set(observed)
    anchors = sorted(a for a in partition if a in proteins and (P.get(a, set()) & partition & obs))
    main, unmatched, n_pos = [], 0, 0
    for a in anchors:
        pos = sorted(P[a] & partition & obs)
        forbidden = {a} | adj[a] | set(P.get(a, ())) | set(string_nbrs.get(a, ()))
        rng = random.Random(f"{seed}|{tag}|{a}")
        chosen = []
        for i in range(n_neg):
            p = pos[i % len(pos)]
            pool = cells.get((deg_bin[p], ann_bin[p]), [])
            pick = None
            for _ in range(max_draws if pool else 0):
                c = rng.choice(pool)
                if c not in forbidden and c not in chosen:
                    pick = c
                    break
            if pick is None:
                unmatched += 1
                continue
            chosen.append(pick)
        g1 = [b for b in sorted(b for b in weak.get(a, ()) if b in partition and b not in adj[a]
                                and b not in P.get(a, ())) if b in adj]
        slot = _slot(proteins[a], "protein_id")
        for grade, ids in ((2, pos), (1, g1), (0, sorted(chosen))):
            for b in ids:
                main.append(_build_record(a, slot, proteins[b], grade))
        n_pos += len(pos)
    random.Random(f"{seed}|{tag}|test").shuffle(main)
    return main, {"anchors": len(anchors), "grade2": n_pos, "grade1": sum(r["job"]["grade"] == 1 for r in main),
                  "grade0": sum(r["job"]["grade"] == 0 for r in main), "unmatched_grade0_draws": unmatched,
                  "pairs": len(main)}, anchors


def score(path, ctx, models, ckpts):
    prep = fc.load_prepared(path, chunk_dir=CHUNKS, log=lambda *_: None)
    text = {m: (fc.zero_shot_scores(prep) if m == "zeroshot" else fc.text_scores(prep, ckpts[m], ctx.config))
            for m in models}
    return prep, text, fc.phi_array(ctx.matchers["X"], prep["uris_a"], prep["uris_b"])


def deltas(A, m, view, w_rec):
    st = fc.fit_arm(ARM, A.view("validation", m))
    if st["w"] != w_rec:
        raise SystemExit(f"weight mismatch {m}")
    tm = fc.anchor_metrics(view["text"], view["ai"])
    fm = fc.anchor_metrics(fc.apply_arm(ARM, st, view), view["ai"])
    return {k: fm[k] - tm[k] for k in an.ALL_METRICS}, tm


def est(per, trained, draws):
    D = {k: np.stack([per[m][k] for m in trained]) for k in an.ALL_METRICS}
    Z = {k: per["zeroshot"][k][None, :] for k in an.ALL_METRICS}
    s = lambda X, d: {k: {x: v for x, v in fc.summarize(X[k], d, None).items() if x in ("point", "ci95", "n_defined")}
                      for k in OUT_METRICS}
    return {"trained": s(D, draws), "zeroshot": s(Z, draws.zero_shot())}


def main() -> int:
    fc.require_hashseed()
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; refusing to overwrite")
    t0 = time.time()
    pins = json.loads(PINS.read_text())
    a = pins["analysis"]
    gates = {}
    # ---- builder inputs, as build_inputs.py
    proteins = {p["protein_id"]: p for p in fc.read_jsonl(fc.MASKED_PROTEINS_REL)}
    pairs = fc.read_jsonl(fc.PAIRS_REL)
    partition = set(fc.exposure_sets([f"{fc.PUB_SPLIT_DIR}/test.jsonl"], [])["exposed"])
    pruned = fc.load_index(fc.PRUNED_INDEX_REL)
    gene_terms = {pid: pruned.closure.get(pid, frozenset()) for pid in proteins}
    ens = fc.ensembl_gene_map(fc.ALIASES_REL, fc.INFO_REL, gene_terms)
    edges = fc.huri_edges(fc.HURI_REL, ens)
    nbrs = fc.string_neighbours(fc.LINKS_REL, fc.INFO_REL, partition)
    csize = {pid: len(v) for pid, v in gene_terms.items()}
    # ---- gate 1
    stored = fc.read_jsonl(HURI_STORED)
    study = fc.build_huri_rows(proteins, pairs, partition, edges, nbrs, csize, fc.FOLD_SEED)["rows"]
    mine, _, _ = build_rows(proteins, pairs, partition, edges, nbrs, csize)
    gates["1a_study_builder_reproduces_stored_huri_file"] = study == stored
    gates["1b_variant_builder_equals_study_builder"] = mine == study
    if not all(gates.values()):
        raise SystemExit(f"gate 1 failed {gates}")
    # ---- STRING positives
    strong = collections.defaultdict(set)
    for pr in pairs:
        if int(pr["grade"]) == 2:
            strong[pr["anchor_id"]].add(pr["partner_id"])
            strong[pr["partner_id"]].add(pr["anchor_id"])
    rows, counts, anchors = build_rows(proteins, pairs, partition, edges, nbrs, csize, pos_adj=strong, tag="stringhuri")
    huri_anchors = set(json.loads((HURI_STORED.parent / "huri_manifest.json").read_text())["anchors"])
    counts["anchors_shared_with_huri_cohort"] = len(huri_anchors & set(anchors))
    counts["huri_cohort"] = {"anchors": len(huri_anchors), "pairs": len(stored)}
    # ---- models
    ctx = sc.Ctx(pins, need_isa=False)
    A = an.Group(GO / "scores" / "A" / "all")
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in A.meta["models"]]
    models = trained + ["zeroshot"]
    ckpts = {}
    for m in trained:
        ck = GO / "cohortA/checkpoints" / f"go_ppi_baseline_{m}" / "best_checkpoint.pt"
        if fc.file_sha256(ck) != A.meta["models"][m]["sha256"]:
            raise SystemExit(f"checkpoint sha mismatch {m}")
        ckpts[m] = ck
    w = {m: A.meta["models"][m]["arms"][ARM]["w"] for m in models}
    # ---- gate 2 + 3: stored HuRI cohort
    H = an.Group(GO / "scores" / "huri" / "all")
    _, text_h, phi_h = score(HURI_STORED, ctx, models, ckpts)
    gates["2a_huri_phi_equals_stored"] = bool(np.array_equal(phi_h, H.files["test"]["phi_X"]))
    gates["2b_huri_text_equals_stored"] = all(np.allclose(text_h[m], H.text[m]["test_text"], atol=1e-5, rtol=0)
                                              for m in models)
    if not (gates["2a_huri_phi_equals_stored"] and gates["2b_huri_text_equals_stored"]):
        raise SystemExit(f"gate 2 failed {gates}")
    per_h = {m: deltas(A, m, H.view("test", m), w[m])[0] for m in models}
    dH = fc.Draws(a["rng"]["huri"], len(trained), len(H.ai["test"].anchors), a["B"])
    eh = est(per_h, trained, dH)
    conf = json.loads(CONF.read_text())["cohorts"]
    ok = all(eh[k][mm]["point"] == conf["huri"][k]["estimates"][ARM][mm]["point"] and
             list(eh[k][mm]["ci95"]) == list(conf["huri"][k]["estimates"][ARM][mm]["ci95"])
             for k in ("trained", "zeroshot") for mm in OUT_METRICS)
    gates["3_huri_analysis_reproduces_confirmatory"] = bool(ok)
    if not ok:
        raise SystemExit("gate 3 failed")
    # ---- new cohort
    work = args.out / "_work"
    work.mkdir(parents=True)
    path = work / "string_huri_built_test.jsonl"
    fc.write_jsonl(path, rows)
    try:
        prep, text_n, phi_n = score(path, ctx, models, ckpts)
        gates["4_all_texts_have_stored_embeddings"] = True
    except Exception as e:  # load_prepared aborts on a missing text
        raise SystemExit(f"gate 4 failed: {e}")
    q = np.asarray(prep["queries"]).astype(object)
    ai = fc.AnchorIndex(q, prep["grades"])
    per_n, lev = {}, {}
    for m in models:
        view = {"text": text_n[m], "phi": {"X": phi_n}, "grades": prep["grades"], "queries": q, "ai": ai}
        per_n[m], tm = deltas(A, m, view, w[m])
        lev[m] = {k: float(np.nanmean(tm[k])) for k in OUT_METRICS}
    dN = fc.Draws(RNG_NEW, len(trained), len(ai.anchors), a["B"])
    en = est(per_n, trained, dN)
    hl = {m: {k: float(np.nanmean(fc.anchor_metrics(H.view("test", m)["text"], H.ai["test"])[k])) for k in OUT_METRICS}
          for m in models}
    mean = lambda L: {k: float(np.mean([L[m][k] for m in trained])) for k in OUT_METRICS}
    pub = {k: {mm: {x: conf["A"][k]["estimates"][ARM][mm][x] for x in ("point", "ci95")} for mm in OUT_METRICS}
           for k in ("trained", "zeroshot")}
    shutil.rmtree(work)
    out = {"label": LABEL, "post_hoc": True, "plan": "results/additional_experiments/plan_exp19_string_huri_built.md",
           "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seconds": round(time.time() - t0, 1),
           "gates": gates, "counts": counts,
           "string_huri_built": {"estimates": en, "text_level_trained_mean": mean(lev), "text_level_zeroshot": lev["zeroshot"]},
           "huri_confirmatory": {"estimates": eh, "text_level_trained_mean": mean(hl), "text_level_zeroshot": hl["zeroshot"]},
           "published_split_confirmatory": pub, "anchors": anchors}
    (args.out / "analysis.json").write_text(json.dumps(fc.json_safe(out), indent=2) + "\n")
    print(json.dumps({"gates": gates, "counts": counts}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
