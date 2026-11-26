"""Camera-ready reviewer request (R2): computing cost of text-only versus fused ranking.

POST HOC, reviewer-requested; descriptive. CPU only, single process.

Times, on the full test files of the protein published split (22,341 pairs) and of
TREC-CT 2022 (35,394 pairs), with the study's own scoring functions:
  offline  - loading the ontology index (closures, information content, MeSH tree);
  online   - MPNet encoding of the texts of a pair list (measured on a sample, scaled),
             text scoring from embeddings (zero-shot cosine; trained head),
             ontology similarity of every pair (exact and hierarchy-aware),
             standardization and fusion.
Each online step is repeated 3 times and the median is reported.

Usage:
    PYTHONHASHSEED=0 HF_HUB_OFFLINE=1 .venv/bin/python scripts/additional_experiments/timing.py \
        --out results/additional_experiments/timing
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

LABEL = "POST HOC: reviewer-requested computing-cost measurement; descriptive"
REPS = 3
N_ENCODE = 256
MPNET_REV = "e8c3b32edf5434bc2275fc9bab85f82640a19130"


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


COLD = {}


def timed(fn, reps=REPS, key=None):
    """Median of ``reps`` runs; the first (cold) run is also kept in COLD[key]."""
    ts, out = [], None
    for _ in range(reps):
        t = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t)
    if key:
        COLD[key] = ts[0]
    return statistics.median(ts), out


def file_texts(rel):
    """Distinct encoder texts of a split file, built exactly as the text scorer builds them."""
    from run_phase1_embedding_evaluation import content_to_text
    seen = {}
    with open(ROOT / rel) as fh:
        for line in fh:
            r = json.loads(line)
            for side, kind in (("resume", "resume"), ("job", "job")):
                t = content_to_text(r[side], kind)
                seen.setdefault(t, None)
    return list(seen)


def once(fn):
    t = time.perf_counter()
    out = fn()
    return time.perf_counter() - t, out


def encode_cost(texts, n_pairs, n_distinct):
    """Seconds per text for MPNet on CPU over a fixed sample; scaled to the file's distinct texts."""
    from huggingface_hub import snapshot_download
    from sentence_transformers import SentenceTransformer
    import torch
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    path = snapshot_download("sentence-transformers/all-mpnet-base-v2", revision=MPNET_REV, local_files_only=True)
    m = SentenceTransformer(path, device="cpu")
    sample = list(texts)[:N_ENCODE]
    m.encode(sample[:16], batch_size=16)  # warm-up
    sec, _ = timed(lambda: m.encode(sample, batch_size=32, convert_to_numpy=True), reps=1)
    per = sec / len(sample)
    return {"sample_texts": len(sample), "seconds_per_text": per,
            "distinct_texts_in_file": n_distinct, "est_seconds_all_texts": per * n_distinct,
            "est_ms_per_pair_amortized": 1000 * per * n_distinct / n_pairs}


GO_STORED = ROOT / "results/additional_experiments/_inputs/goppi_confirm/results/go_ppi_fusion_confirm"
TR_STORED = ROOT / "results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm"


def gate(name, ok, detail=""):
    """Abort unless a timed computation reproduces the stored confirmatory array."""
    GATES[name] = bool(ok)
    if not ok:
        raise SystemExit(f"gate failed: {name} {detail}")


GATES = {}


def proteins():
    from go_ppi_domain import fusion_confirm as fc
    sc = fc.load_script_module("scripts/go_ppi_fusion_confirm/score.py", "score_go")
    pins = json.loads((ROOT / "results/go_ppi_fusion_confirm/pins_r3.json").read_text())
    t_index, ctx = once(lambda: sc.Ctx(pins, need_isa=False))
    ca = pins["cohortA"]
    f = sc.masked_prepared(ctx, ca["test"], "A_test", ca["aligned_published"]["test"])
    n = len(f["anchors"])
    q = np.asarray(f["queries"])
    stored = np.load(ROOT / "results/m3_baselines/_inputs/go_ppi/scores/A/all/phis_test.npz")
    gate("proteins/pair_order", np.array_equal(np.asarray(f["anchors"]).astype(str), stored["anchors"].astype(str))
         and np.array_equal(np.asarray(f["partners"]).astype(str), stored["partners"].astype(str)))
    ckpt = GO_STORED / "cohortA/checkpoints/go_ppi_baseline_f100_s42/best_checkpoint.pt"
    sel = json.loads((GO_STORED / "scores/A/all/selected_w.json").read_text())["models"]["f100_s42"]
    gate("proteins/checkpoint_sha", fc.file_sha256(ckpt) == sel["sha256"])
    t_zs, zs = timed(lambda: fc.zero_shot_scores(f))
    t_tr, tr = timed(lambda: fc.text_scores(f, ckpt, ctx.config))
    z0 = np.load(GO_STORED / "scores/A/all/zeroshot.npz")["test_text"]
    z1 = np.load(GO_STORED / "scores/A/all/f100_s42.npz")["test_text"]
    gate("proteins/zero_shot_equals_stored", np.allclose(zs, z0, atol=1e-6, rtol=0), float(np.max(np.abs(zs - z0))))
    gate("proteins/trained_equals_stored", np.allclose(tr, z1, atol=1e-5, rtol=0), float(np.max(np.abs(tr - z1))))
    t_x, px = timed(lambda: fc.phi_array(ctx.matchers["X"], f["uris_a"], f["uris_b"]), key="proteins/phi_exact_overlap")
    t_p, pp = timed(lambda: fc.phi_array(ctx.matchers["P"], f["uris_a"], f["uris_b"]), key="proteins/phi_simgic")
    gate("proteins/phi_exact_equals_stored", np.array_equal(px, stored["phi_X"]))
    gate("proteins/phi_simgic_equals_stored", np.array_equal(pp, stored["phi_P"]))
    ai = fc.AnchorIndex(q, f["grades"])

    def zfuse():
        return fc.fuse(fc.anchor_z(tr, ai), fc.anchor_z(px, ai), 0.5)
    t_f, _ = timed(zfuse)
    texts = file_texts(ca["test"])
    return {"file": "proteins, published split, test (masked text, as in the paper)", "n_pairs": n,
            "n_queries": int(len(np.unique(q))), "trained_checkpoint": "cohort A f100_s42",
            "offline_seconds": {"load_go_indexes_pruned_and_unpruned_with_closures_and_ic": t_index},
            "online_seconds": {"text_zero_shot_cosine": t_zs, "text_trained_head": t_tr,
                               "phi_exact_overlap": t_x, "phi_simgic": t_p, "standardize_and_fuse": t_f},
            "n_distinct_proteins": int(len(texts)), "_texts": texts}


def trials():
    from trials_domain import fusion_confirm as fc
    score = _load("scripts/trials_fusion_confirm/score.py", "score_tr")
    pins = json.loads((ROOT / "results/m3_baselines/_inputs/trials/pins_r2.json").read_text())
    config = score.load_config()
    t_index, matchers = once(lambda: fc.build_matchers(config))
    frozen = fc.load_frozen_cache(fc.ORIGINAL_CACHE_REL)
    test = fc.load_split(fc.TEST2022_REL, frozen, published_chunk_dir=pins["published_prepared_cache"]["test_dir"])
    n = len(test["queries"])
    q = np.asarray(test["queries"])
    sel = json.loads((TR_STORED / "scores/2022/all/selected_w.json").read_text())["models"]["f100_s21"]
    ckpt = TR_STORED / "cohort2022/checkpoints/trials_baseline_f100_s21/best_checkpoint.pt"
    gate("trials/checkpoint_sha", fc.file_sha256(ckpt) == sel["sha256"])
    st = np.load(TR_STORED / "scores/2022/all/f100_s21.npz")
    gate("trials/pair_order", np.array_equal(np.asarray(test["queries"]).astype(str), st["test_patients"].astype(str))
         and np.array_equal(np.asarray(test["nct_ids"]).astype(str),
                            st["test_nct_ids"].astype(str)))
    t_zs, zs = timed(lambda: fc.zero_shot_scores(test))
    z0 = np.load(TR_STORED / "scores/2022/all/zeroshot.npz")["test_text"]
    gate("trials/zero_shot_equals_stored", np.allclose(zs, z0, atol=1e-6, rtol=0), float(np.max(np.abs(zs - z0))))
    t_tr, tr = timed(lambda: np.asarray(fc.epf().text_scores(test, str(ckpt), config), dtype=np.float64))
    gate("trials/trained_equals_stored", np.allclose(tr, st["test_text"], atol=1e-5, rtol=0),
         float(np.max(np.abs(tr - st["test_text"]))))
    out_tr = {"text_trained_head": t_tr}
    t_h, ph = timed(lambda: fc.phi_scores(matchers["hierarchy"], test["topic_uris"], test["trial_uris"]), key="trials/phi_hierarchy_credited")
    t_e, pe = timed(lambda: fc.phi_scores(matchers["exact"], test["topic_uris"], test["trial_uris"]), key="trials/phi_exact")
    gate("trials/phi_hierarchy_equals_stored", np.array_equal(ph, st["test_phi_hierarchy"]))
    gate("trials/phi_exact_equals_stored", np.array_equal(pe, st["test_phi_exact"]))
    ts, ps = fc.zstats(zs), fc.zstats(ph)
    t_f, _ = timed(lambda: fc.fuse(fc.zapply(zs, ts), fc.zapply(ph, ps), 0.3))
    texts = file_texts(fc.TEST2022_REL)
    return {"file": "TREC-CT 2022, test", "trained_checkpoint": "cohort 2022 f100_s21", "n_pairs": n, "n_queries": int(len(np.unique(q))),
            "offline_seconds": {"build_or_load_mesh_index_and_matchers": t_index},
            "online_seconds": {"text_zero_shot_cosine": t_zs, **out_tr,
                               "phi_hierarchy_credited": t_h, "phi_exact": t_e, "standardize_and_fuse": t_f},
            "n_distinct_texts": int(len(test["base"])), "_texts": texts}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--no-encode", action="store_true")
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; refusing to overwrite")
    res = {"label": LABEL, "post_hoc": True, "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "machine": {"platform": platform.platform(), "processor": platform.processor(), "cpus": os.cpu_count(),
                       "python": sys.version.split()[0]}, "reps": REPS, "domains": {}}
    for name, fn in (("proteins", proteins), ("trials", trials)):
        r = fn()
        texts = r.pop("_texts")
        distinct = r.get("n_distinct_texts") or r.get("n_distinct_proteins")
        if not args.no_encode and texts:
            r["online_seconds_encode_mpnet"] = encode_cost(texts, r["n_pairs"], distinct)
        on = r["online_seconds"]
        text_key = "text_trained_head" if "text_trained_head" in on else "text_zero_shot_cosine"
        phi_keys = [k for k in on if k.startswith("phi_")]
        r["cold_first_pass_seconds"] = {k.split("/", 1)[1]: v for k, v in COLD.items() if k.startswith(name + "/")}
        r["per_pair_microseconds"] = {k: 1e6 * v / r["n_pairs"] for k, v in on.items()}
        cold = r["cold_first_pass_seconds"]
        r["fusion_overhead_vs_text_scoring"] = {k: (on[k] + on["standardize_and_fuse"]) / on[text_key] for k in phi_keys}
        r["fusion_overhead_vs_text_scoring_cold_phi"] = {
            k: (cold[k] + on["standardize_and_fuse"]) / on[text_key] for k in phi_keys if k in cold}
        if "online_seconds_encode_mpnet" in r:
            enc = r["online_seconds_encode_mpnet"]["est_seconds_all_texts"]
            r["fusion_overhead_vs_encode_plus_text_cold_phi"] = {
                k: (cold[k] + on["standardize_and_fuse"]) / (enc + on[text_key]) for k in phi_keys if k in cold}
        res["domains"][name] = r
        print(name, json.dumps(r, indent=1, default=float)[:2500], flush=True)
    res["gates"] = GATES
    args.out.mkdir(parents=True)
    (args.out / "timing.json").write_text(json.dumps(res, indent=2, default=float) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
