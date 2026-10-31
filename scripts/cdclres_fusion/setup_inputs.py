#!/usr/bin/env python3
"""Inputs for the CDCLRES post hoc runs (plan §8.1): checkpoint download with sha256 manifest,
the A-pub stored group, the single-factor config audit, best-checkpoint checks, negative-rule
coverage counts and the arm-rule table. Touches no test metric.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (APUB_DIR, CKPT_DIR, GO_ARMS, HF_DATA, HF_RESULTS, INPUTS, PINS_GO, PINS_TRIALS,  # noqa: E402
                    POST_HOC_LABEL, PROT_ARMS, ROOT, SEEDS, TRIALS_ARMS, TRIALS_MESH_ARMS, ckpt_path, env_ok,
                    family, meta_dir, read_json, run_name, sha256_file, utc, write_json)

TRIALS_ALLOWED = {"trials_mesh_tiered_negatives", "trials_tier_sampling", "trials_mesh_tier_scope", "mesh_similarity_mode"}
GO_ALLOWED = {"go_ppi_go_tiered_negatives", "go_ppi_tier_sampling", "go_aspect", "go_similarity_mode"}
DRIFT = {"ontology_rank_tie_break": False, "ordinal_judged_floor": False, "ordinal_phi_source": "precomputed",
         "trials_common_validation": False, "trials_soft_guidance": "", "trials_soft_mix": 0.5,
         "trials_soft_temperature": 0.2}
IGNORE = {"output_dir", "random_seed", "seed", "checkpoint_dir", "log_dir", "experiment_name", "run_name"}
REMOTE = "<remote-checkout>/"
EXPECT = {"trials": {"loss_type": "infonce", "train_file": "preprocess/trec_ct_lc/frac_100/train.jsonl",
                     "train_records": 4408, "train_pools": 60, "validation_pools": 15,
                     "validation_path": "preprocess/trec_ct_lc/validation_positive.jsonl"},
          "proteins": {"loss_type": "go_ordinal", "train_file": "preprocess/go_ppi_lc/frac_100/train.jsonl",
                       "train_records": 15708, "train_pools": 4948, "validation_pools": 697,
                       "validation_path": "preprocess/go_ppi_lc/validation_positive.jsonl"}}


def download(info):
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi()
    rev = {HF_RESULTS: api.dataset_info(HF_RESULTS).sha, HF_DATA: api.dataset_info(HF_DATA).sha}
    files = []
    t0 = time.time()
    for domain, arms in (("trials", TRIALS_ARMS), ("proteins", PROT_ARMS)):
        for arm in arms:
            for s in SEEDS:
                rel = f"{family(domain)}/{run_name(domain, arm, s)}/best_checkpoint.pt"
                p = Path(hf_hub_download(HF_RESULTS, rel, repo_type="dataset", revision=rev[HF_RESULTS],
                                         local_dir=str(CKPT_DIR)))
                assert p == ckpt_path(domain, arm, s), p
                files.append({"repo": HF_RESULTS, "path": rel, "local": str(p.relative_to(ROOT)),
                              "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    pins = read_json(PINS_GO)
    apub = []
    for r in pins["published_checkpoints"]:
        apub.append(f"f{r['fraction']}_s{r['seed']}.npz")
    apub += ["phis_test.npz", "phis_validation.npz", "selected_w.json"]
    for name in apub:
        rel = f"results/go_ppi_fusion_confirm/scores/apub/all/{name}"
        p = Path(hf_hub_download(HF_DATA, rel, repo_type="dataset", revision=rev[HF_DATA], local_dir=str(INPUTS / "_hfdata")))
        dst = APUB_DIR / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            dst.symlink_to(p)
        files.append({"repo": HF_DATA, "path": rel, "local": str(dst.relative_to(ROOT)),
                      "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    info["download_seconds"] = round(time.time() - t0, 1)
    info["hf_revisions"] = rev
    info["files"] = files
    info["n_checkpoints"] = sum(f["path"].endswith("best_checkpoint.pt") for f in files)
    info["checkpoint_bytes"] = sum(f["bytes"] for f in files if f["path"].endswith(".pt"))


def strip_remote(v):
    return v[len(REMOTE):] if isinstance(v, str) and v.startswith(REMOTE) else v


def audit(domain, arms, allowed):
    out = {"runs": {}, "differing_key_sets": {}}
    drift_present = []
    for arm in arms:
        for s in SEEDS:
            md = meta_dir(domain, arm, s)
            cfg = read_json(md / "training_config.json")
            man = read_json(md / "lc_manifest.json")
            base = read_json(meta_dir(domain, "randwin", s) / "training_config.json")
            keys = {k for k in set(cfg) | set(base) if k not in IGNORE and strip_remote(cfg.get(k)) != strip_remote(base.get(k))}
            if all(k in cfg for k in DRIFT):
                for k, v in DRIFT.items():
                    if cfg[k] != v:
                        raise SystemExit(f"{run_name(domain, arm, s)} drift key {k}={cfg[k]!r} != default {v!r}")
                drift_present.append(run_name(domain, arm, s))
            elif any(k in cfg for k in DRIFT):
                raise SystemExit(f"{run_name(domain, arm, s)}: partial drift-key set")
            drift = keys & set(DRIFT)
            beh = keys - set(DRIFT)
            if not beh <= allowed:
                raise SystemExit(f"{run_name(domain, arm, s)} differs from randwin s{s} in {sorted(beh - allowed)}")
            e = EXPECT[domain]
            chk = {"loss_type": cfg["loss_type"], "train_file": strip_remote(man["train_file"]),
                   "train_records": man["train_records"], "train_pools": man["attach"]["train_pools"],
                   "validation_pools": man["attach"]["validation_pools"],
                   "validation_path": strip_remote(cfg["validation_path"])}
            if chk != e:
                raise SystemExit(f"{run_name(domain, arm, s)} manifest {chk} != {e}")
            if domain == "proteins" and float(cfg.get("go_ontology_loss_weight", 0.0)) != 0.0:
                raise SystemExit("go_ontology_loss_weight != 0")
            fixed = {k: cfg.get(k) for k in ("temperature", "learning_rate", "batch_size", "num_epochs",
                                             "max_negatives_per_anchor", "projection_dim", "projection_dropout",
                                             "freeze_text_encoder", "text_encoder_model")}
            out["runs"][run_name(domain, arm, s)] = {"behavioural_keys_vs_randwin": sorted(beh),
                                                    "inert_drift_keys_vs_randwin": sorted(drift), "fixed": fixed}
            out["differing_key_sets"].setdefault(json.dumps(sorted(beh)), []).append(run_name(domain, arm, s))
    fx = {json.dumps(v["fixed"], sort_keys=True) for v in out["runs"].values()}
    if len(fx) != 1:
        raise SystemExit(f"{domain}: hyperparameters differ across runs: {fx}")
    out["fixed_hyperparameters"] = json.loads(fx.pop())
    out["drift_keys_present_in"] = sorted(drift_present)
    if domain == "proteins":
        exp = sorted([run_name("proteins", a, 123) for a in PROT_ARMS] +
                     [run_name("proteins", a, 87) for a in GO_ARMS if a != "go_P_exact"])
        if sorted(drift_present) != exp:
            raise SystemExit(f"drift-key presence set differs from plan: {sorted(set(drift_present) ^ set(exp))}")
        diff87 = sorted(r for r, v in out["runs"].items() if v["inert_drift_keys_vs_randwin"])
        exp87 = sorted(run_name("proteins", a, 87) for a in GO_ARMS if a != "go_P_exact")
        if diff87 != exp87:
            raise SystemExit(f"drift-key difference set differs from plan: {diff87}")
        out["drift_note"] = ("7 inert TrainingConfig keys at default values; present in all s123 configs and the s87 "
                             "configs of the 11 GO arms other than go_P_exact; not read by the GO/PPI path")
    return out


def best_ckpt_checks():
    import torch
    out = {}
    for domain, arms in (("trials", TRIALS_ARMS), ("proteins", PROT_ARMS)):
        for arm in arms:
            for s in SEEDS:
                c = torch.load(ckpt_path(domain, arm, s), map_location="cpu", weights_only=False)
                vl = read_json(meta_dir(domain, arm, s) / "training_results.json")["validation_losses"]
                mn = min(vl)
                ok = abs(float(c["val_loss"]) - mn) <= 1e-9 and vl.index(mn) == int(c["epoch"])
                keys = sorted(c["model_state_dict"])
                if not ok or keys != ['projection_head.0.bias', 'projection_head.0.weight',
                                      'projection_head.3.bias', 'projection_head.3.weight']:
                    raise SystemExit(f"{run_name(domain, arm, s)}: best checkpoint epoch {c['epoch']} val {c['val_loss']} "
                                     f"vs min {mn} at {vl.index(mn)}; keys {keys}")
                out[run_name(domain, arm, s)] = {"epoch": int(c["epoch"]), "val_loss": float(c["val_loss"]),
                                                 "min_validation_loss": mn, "n_epochs": len(vl)}
                del c
    return out


def go_coverage():
    sys.path.insert(0, str(ROOT))
    from go_ppi_domain.run_config import build_go_matcher
    anchors = set()
    for line in open(ROOT / "preprocess/go_ppi_lc/frac_100/train.jsonl", encoding="utf-8"):
        if line.strip():
            anchors.add(json.loads(line)["resume"]["protein_id"])
    out = {"index_sha256": {b: sha256_file(ROOT / f"preprocess/go_ppi/go_index_{b}.pkl") for b in "PFC"}}
    expected = {"P": 0, "A": 0, "F": 486, "C": 25}
    cache = {}
    for arm in GO_ARMS:
        cfg = read_json(meta_dir("proteins", arm, 13) / "training_config.json")
        ns = SimpleNamespace(**{k: strip_remote(v) for k, v in cfg.items()})
        key = (ns.go_aspect, ns.go_similarity_mode)
        if ns.go_aspect not in cache:
            m = build_go_matcher(ns)
            cache[ns.go_aspect] = sum(1 for a in anchors if not m.terms_for_gene(a))
        n_un = cache[ns.go_aspect]
        out[arm] = {"go_aspect": key[0], "go_similarity_mode": key[1], "n_anchors": len(anchors),
                    "n_unannotated": n_un, "share": n_un / len(anchors),
                    "expected_unannotated": expected[ns.go_aspect], "matches_expected": n_un == expected[ns.go_aspect]}
    if len(anchors) != 4547:
        raise SystemExit(f"{len(anchors)} training anchors != 4547")
    for arm, v in out.items():
        if arm != "index_sha256" and v["go_aspect"] in ("P", "A") and v["n_unannotated"] != 0:
            raise SystemExit(f"{arm}: {v['n_unannotated']} unannotated anchors in a BP/all-branch arm")
    return out


def trials_coverage():
    pats = {}
    for line in open(ROOT / "preprocess/trec_ct_lc/frac_100/train.jsonl", encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            pid = r["resume"].get("topic_id") or r["metadata"]["resume_id"]
            pats.setdefault(pid, bool(r["resume"].get("coarse_uris")))
    no = sorted(p for p, v in pats.items() if not v)
    if len(pats) != 60 or len(no) != 2:
        raise SystemExit(f"trials coverage: {len(pats)} patients, {len(no)} without descriptors (plan: 60, 2)")
    return {arm: {"n_patients": len(pats), "n_without_descriptors": len(no), "patients_without_descriptors": no,
                  "rule_for_them": "control rule (random 34% window for both tiers)"} for arm in TRIALS_MESH_ARMS}


def arm_rules():
    tr = {"randwin": {"tier_scope": None, "similarity": None,
                      "rule": "random 34% window in both lower-grade pools (ineligible, not relevant)"}}
    for arm in TRIALS_MESH_ARMS:
        _, sim, scope = arm.split("_", 2)
        tiers = {"both": "both pools", "ineligible": "ineligible pool", "not_relevant": "not-relevant pool"}[scope]
        rest = "" if scope == "both" else "; other pool random 34% window"
        tr[arm] = {"tier_scope": scope, "similarity": sim,
                   "rule": f"{tiers}: MeSH-closest 34% window ({sim} disease-descriptor similarity){rest}"}
    br = {"P": "biological process", "F": "molecular function", "C": "cellular component", "A": "all three branches"}
    pr = {"randwin": {"go_branch": None, "similarity": None, "rule": "random 34% window in both pools"}}
    for arm in GO_ARMS:
        _, b, sim = arm.split("_")
        pr[arm] = {"go_branch": br[b], "similarity": sim,
                   "rule": f"both pools: GO-closest 34% window ({br[b]}, {sim}); anchors without an annotation in the "
                           f"branch draw from the full pool at random"}
    return {"trials": tr, "proteins": pr}


def main():
    env_ok()
    t0 = time.time()
    info = {"post_hoc": True, "label": POST_HOC_LABEL, "started_utc": utc()}
    download(info)
    audit_out = {"trials": audit("trials", TRIALS_ARMS, TRIALS_ALLOWED), "proteins": audit("proteins", PROT_ARMS, GO_ALLOWED)}
    write_json(INPUTS / "config_audit.json", audit_out)
    info["best_checkpoint"] = best_ckpt_checks()
    pins_tr, pins_go = read_json(PINS_TRIALS), read_json(PINS_GO)
    chk = {}
    for pins in (pins_tr, pins_go):
        for p, h in pins["inputs"].items():
            if (ROOT / p).exists() and p.startswith(("preprocess/trec_ct", "preprocess/go_ppi", "embedding_cache/")):
                chk[p] = {"pinned": h, "local": sha256_file(ROOT / p)}
    bad = {p: v for p, v in chk.items() if v["pinned"] != v["local"]}
    if bad:
        raise SystemExit(f"local inputs differ from pins: {bad}")
    info["pinned_inputs_checked"] = chk
    write_json(INPUTS / "go_arm_coverage.json", go_coverage())
    write_json(INPUTS / "trials_arm_coverage.json", trials_coverage())
    write_json(INPUTS / "arm_rules.json", arm_rules())
    info["seconds"] = round(time.time() - t0, 1)
    info["finished_utc"] = utc()
    write_json(INPUTS / "manifest.json", info)
    print(f"setup done: {info['n_checkpoints']} checkpoints, {info['checkpoint_bytes']} bytes, {info['seconds']}s; "
          f"{len(chk)} pinned inputs equal")


if __name__ == "__main__":
    main()
