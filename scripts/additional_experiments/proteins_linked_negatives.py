"""Camera-ready reviewer request (R1): protein negatives linked only by non-experimental STRING evidence.

POST HOC, reviewer-requested; descriptive. The plan, fixed before running, is
results/additional_experiments/plan_exp18_textmining_negatives.md.

Published-split test file (masked text, pruned GO-BP), grade-2 and grade-1 candidates
unchanged, grade-0 candidates replaced per anchor by the same number of proteins STRING
links to the anchor with experimental score 0 and database or text-mining score > 0.
The 19 trained published-split encoders and zero-shot MPNet score the new pairs; AZ-X
fusion uses each model's stored validation-selected weight; cohort-A bootstrap draws.

Usage:
    PYTHONHASHSEED=0 .venv/bin/python scripts/additional_experiments/proteins_linked_negatives.py \
        --out results/additional_experiments/proteins_linked_negatives
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from go_ppi_domain import fusion_confirm as fc  # noqa: E402
from go_ppi_domain.data_converter import load_protein_info  # noqa: E402

LABEL = "POST HOC: reviewer-requested negatives linked only by non-experimental STRING evidence; descriptive"
GO = ROOT / "results/additional_experiments/_inputs/goppi_confirm/results/go_ppi_fusion_confirm"
SCORES = GO / "scores"
PINS = ROOT / "results/go_ppi_fusion_confirm/pins_r3.json"
CONF = ROOT / "results/go_ppi_fusion_confirm/analysis.json"
LINKS = ROOT / "dataset/go_ppi/bulk/9606.protein.links.detailed.v12.0.txt.gz"
INFO = ROOT / "dataset/go_ppi/bulk/9606.protein.info.v12.0.txt.gz"
ARM = "AZ-X"
OUT_METRICS = ("pooled", "hard", "easy", "ap", "ndcg10")

an = fc.load_script_module("scripts/go_ppi_fusion_confirm/analyze.py", "an_go")
sc = fc.load_script_module("scripts/go_ppi_fusion_confirm/score.py", "score_go")


def job_from_protein(p, grade=0, label="no_fit"):
    return {"partner_id": p["protein_id"], "encoder_view": p["encoder_view"], "skill_uris": p["go_uris"],
            "coarse_uris": p["coarse_uris"], "title": p["gene"], "grade": grade, "original_label": label}


def text_sha(job):
    from run_phase1_embedding_evaluation import content_to_text
    return hashlib.sha256(content_to_text(job, "job").encode("utf-8")).hexdigest()


def score_file(path, ctx, models, ckpts):
    prep = fc.load_prepared(path, chunk_dir=ROOT / "results/go_ppi_fusion_confirm/prepared_embeddings/go_ppi_masked",
                            log=lambda *_: None)
    text = {m: (fc.zero_shot_scores(prep) if m == "zeroshot" else fc.text_scores(prep, ckpts[m], ctx.config))
            for m in models}
    phi = fc.phi_array(ctx.matchers["X"], prep["uris_a"], prep["uris_b"])
    return prep, text, phi


def deltas(group, model, test_view, recorded_w):
    val = group.view("validation", model)
    st = fc.fit_arm(ARM, val)
    if st["w"] != recorded_w:
        raise SystemExit(f"gate 3 failed: {model} recomputed w {st['w']} != stored {recorded_w}")
    tm = fc.anchor_metrics(test_view["text"], test_view["ai"])
    fm = fc.anchor_metrics(fc.apply_arm(ARM, st, test_view), test_view["ai"])
    return {m: fm[m] - tm[m] for m in an.ALL_METRICS}, tm, fm


def summarize(D, draws):
    return {m: {k: v for k, v in fc.summarize(D[m], draws, None).items() if k in ("point", "ci95")}
            for m in OUT_METRICS}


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
    ctx = sc.Ctx(pins, need_isa=False)
    A = an.Group(SCORES / "A" / "all")
    trained = [f"f{r['fraction']}_s{r['seed']}" for r in pins["cohortA"]["new_runs"]
               if f"f{r['fraction']}_s{r['seed']}" in A.meta["models"]]
    models = trained + ["zeroshot"]
    ckpts = {}
    for m in trained:
        ck = GO / "cohortA/checkpoints" / f"go_ppi_baseline_{m}" / "best_checkpoint.pt"
        if fc.file_sha256(ck) != A.meta["models"][m]["sha256"]:
            raise SystemExit(f"checkpoint sha mismatch {m}")
        ckpts[m] = ck
    rec_w = {m: A.meta["models"][m]["arms"][ARM]["w"] for m in models}
    fractions = [int(n.split("_")[0][1:]) for n in trained]
    dA = fc.Draws(a["rng"]["A"], len(trained), len(A.ai["test"].anchors), a["B"], strata=fractions,
                  extra_models=len(pins["published_checkpoints"]))
    dZ = dA.zero_shot()

    # ---- gate 4: stored arrays reproduce the confirmatory cohort-A estimates
    conf = json.loads(CONF.read_text())["cohorts"]["A"]
    orig = {}
    for m in models:
        orig[m], _, _ = deltas(A, m, A.view("test", m), rec_w[m])
    gates["3_weights_equal_stored"] = True
    DT = {k: np.stack([orig[m][k] for m in trained]) for k in an.ALL_METRICS}
    DZ = {k: orig["zeroshot"][k][None, :] for k in an.ALL_METRICS}
    est_o = {"trained": summarize(DT, dA), "zeroshot": summarize(DZ, dZ)}
    ok = True
    for kind in ("trained", "zeroshot"):
        ref = conf[kind]["estimates"][ARM]
        for k in OUT_METRICS:
            ok &= est_o[kind][k]["point"] == ref[k]["point"] and list(est_o[kind][k]["ci95"]) == list(ref[k]["ci95"])
    gates["4_original_analysis_reproduces_confirmatory"] = bool(ok)
    if not ok:
        raise SystemExit("gate 4 failed")

    # ---- gate 1: grade-0 records rebuild from the masked protein file
    test_path = pins["cohortA"]["test"]
    recs = fc.read_jsonl(test_path)
    P = {p["protein_id"]: p for p in fc.read_jsonl(fc.MASKED_PROTEINS_REL)}
    g0 = [r for r in recs if r["metadata"]["go_grade"] == 0]
    gates["1_grade0_records_rebuild"] = all(job_from_protein(P[r["job"]["partner_id"]]) == r["job"] for r in g0)
    if not gates["1_grade0_records_rebuild"]:
        raise SystemExit("gate 1 failed")

    # ---- gate 2: rescoring the original file equals the stored arrays
    _, text_o, phi_o = score_file(ROOT / test_path, ctx, models, ckpts)
    gates["2a_phi_equals_stored"] = bool(np.array_equal(phi_o, A.files["test"]["phi_X"]))
    gates["2b_text_equals_stored"] = all(np.allclose(text_o[m], A.text[m]["test_text"], atol=1e-5, rtol=0)
                                         for m in models)
    if not (gates["2a_phi_equals_stored"] and gates["2b_text_equals_stored"]):
        raise SystemExit(f"gate 2 failed {gates}")

    # ---- build linked-only negatives
    chunk_keys = set(fc.load_chunks(ROOT / "results/go_ppi_fusion_confirm/prepared_embeddings/go_ppi_masked"))
    ensp2gene, _ = load_protein_info(INFO)
    anchors = {r["metadata"]["resume_id"] for r in recs}
    keep_partner = defaultdict(set)
    for r in recs:
        keep_partner[r["metadata"]["resume_id"]].add(r["job"]["partner_id"])
    eligible = {pid for pid, p in P.items() if text_sha(job_from_protein(p)) in chunk_keys}
    pool = defaultdict(set)
    chan = defaultdict(lambda: {"textmining_only": 0, "database_only": 0, "both": 0})
    with gzip.open(LINKS, "rt") as fh:
        h = fh.readline().split()
        ix = {k: i for i, k in enumerate(h)}
        for line in fh:
            x = line.split()
            a_, b_ = ensp2gene.get(x[0]), ensp2gene.get(x[1])
            if a_ not in anchors or b_ not in eligible or a_ == b_:
                continue
            exp, db, tm = int(x[ix["experimental"]]), int(x[ix["database"]]), int(x[ix["textmining"]])
            if exp == 0 and (db > 0 or tm > 0) and b_ not in keep_partner[a_] and b_ not in pool[a_]:
                pool[a_].add(b_)
                chan[a_]["both" if db > 0 and tm > 0 else ("database_only" if db > 0 else "textmining_only")] += 1
    need = defaultdict(int)
    for r in g0:
        need[r["metadata"]["resume_id"]] += 1
    short = [x for x in need if len(pool[x]) < need[x]]
    if short:
        raise SystemExit(f"{len(short)} anchors have too few linked-only candidates")
    pick = {x: random.Random(f"camera18|{x}").sample(sorted(pool[x]), need[x]) for x in need}
    used = defaultdict(int)
    new = []
    for r in recs:
        if r["metadata"]["go_grade"] != 0:
            new.append(r)
            continue
        x = r["metadata"]["resume_id"]
        b = pick[x][used[x]]
        used[x] += 1
        q = copy.deepcopy(r)
        q["job"] = job_from_protein(P[b])
        q["metadata"]["partner_id"] = b
        new.append(q)
    work = args.out / "_work"
    work.mkdir(parents=True)
    new_path = work / "test_linked_negatives.jsonl"
    with open(new_path, "w") as fh:
        for r in new:
            fh.write(json.dumps(r) + "\n")
    prep_n, text_n, phi_n = score_file(new_path, ctx, models, ckpts)
    q = np.asarray(prep_n["queries"]).astype(object)
    ai = fc.AnchorIndex(q, prep_n["grades"])
    if not np.array_equal(ai.anchors, A.ai["test"].anchors):
        raise SystemExit("anchor order differs")
    newd, lev = {}, {}
    for m in models:
        view = {"text": text_n[m], "phi": {"X": phi_n}, "grades": prep_n["grades"], "queries": q, "ai": ai}
        newd[m], tm, fm = deltas(A, m, view, rec_w[m])
        lev[m] = {"text": {k: float(np.nanmean(tm[k])) for k in OUT_METRICS},
                  "fused": {k: float(np.nanmean(fm[k])) for k in OUT_METRICS}}
    DTn = {k: np.stack([newd[m][k] for m in trained]) for k in an.ALL_METRICS}
    DZn = {k: newd["zeroshot"][k][None, :] for k in an.ALL_METRICS}
    est_n = {"trained": summarize(DTn, dA), "zeroshot": summarize(DZn, dZ)}
    gates["5_hard_auc_unchanged"] = bool(all(np.allclose(newd[m]["hard"], orig[m]["hard"], equal_nan=True) for m in models))
    olev = {}
    for m in models:
        _, tm, fm = deltas(A, m, A.view("test", m), rec_w[m])
        olev[m] = {"text": {k: float(np.nanmean(tm[k])) for k in OUT_METRICS},
                   "fused": {k: float(np.nanmean(fm[k])) for k in OUT_METRICS}}

    def mean_levels(L, names):
        return {s: {k: float(np.mean([L[m][s][k] for m in names])) for k in OUT_METRICS} for s in ("text", "fused")}
    phi0 = {"original_grade0_mean_phi_X": float(np.mean(A.files["test"]["phi_X"][A.files["test"]["grades"] == 0])),
            "linked_grade0_mean_phi_X": float(np.mean(phi_n[prep_n["grades"] == 0])),
            "original_grade0_share_phi_gt0": float(np.mean(A.files["test"]["phi_X"][A.files["test"]["grades"] == 0] > 0)),
            "linked_grade0_share_phi_gt0": float(np.mean(phi_n[prep_n["grades"] == 0] > 0))}
    tot = {k: sum(c[k] for c in chan.values()) for k in ("textmining_only", "database_only", "both")}
    import shutil
    shutil.rmtree(work)
    out = {"label": LABEL, "post_hoc": True, "plan": "results/additional_experiments/plan_exp18_textmining_negatives.md",
           "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seconds": round(time.time() - t0, 1),
           "gates": gates, "n_anchors": int(len(ai.anchors)), "n_pairs": int(len(q)), "n_replaced": len(g0),
           "pool": {"median_per_anchor": int(np.median([len(pool[x]) for x in need])),
                    "min_per_anchor": int(min(len(pool[x]) for x in need)), "channel_counts": tot},
           "phi_on_negatives": phi0, "weights": rec_w,
           "original": {"estimates": est_o, "levels_trained": mean_levels(olev, trained),
                        "levels_zeroshot": olev["zeroshot"]},
           "linked_negatives": {"estimates": est_n, "levels_trained": mean_levels(lev, trained),
                                "levels_zeroshot": lev["zeroshot"]},
           "picked_partners": pick}
    (args.out / "analysis.json").write_text(json.dumps(fc.json_safe(out), indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("gates", "n_anchors", "n_pairs", "n_replaced", "pool", "phi_on_negatives")},
                     indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
