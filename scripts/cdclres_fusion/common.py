"""Shared paths, labels, arm lists and helpers for the CDCLRES post hoc fusion runs.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives;
not preregistered; descriptive, uncorrected. Nothing here modifies the paper's fusion,
evaluation, weight-selection or bootstrap code; it only imports and calls it.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("m3_common", ROOT / "scripts/m3_baselines/common.py")
_m3 = importlib.util.module_from_spec(_spec)
sys.modules["m3_common"] = _m3
_spec.loader.exec_module(_m3)
lib_versions, sha256_arr, sha256_file, strip_T, utc, write_json = (
    _m3.lib_versions, _m3.sha256_arr, _m3.sha256_file, _m3.strip_T, _m3.utc, _m3.write_json)

OUT = ROOT / "results" / "cdclres_fusion"
INPUTS = OUT / "_inputs"
GATE_DIR = OUT / "_gate"
CKPT_DIR = INPUTS / "checkpoints"
HFR = INPUTS / "_hf_results"
LOG = OUT / "_logs" / "experiments_log.md"
HF_RESULTS = os.environ.get("ONTOFUSION_ENCODER_REPO", "ANONYMIZED/encoder-archive")
HF_DATA = os.environ.get("ONTOFUSION_SCORE_REPO", "ANONYMIZED/score-archive")
POST_HOC_LABEL = ("POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; "
                  "not preregistered; descriptive, uncorrected")

SEEDS = [13, 21, 42, 87, 123]
TRIALS_FAMILY = "clinical-trial/mesh_disease_decomposition"
GO_FAMILY = "GO/go_decomposition_go_ordinal"
TRIALS_MESH_ARMS = ["disease_exact_both", "disease_exact_ineligible", "disease_exact_not_relevant",
                    "disease_hierarchy_both", "disease_hierarchy_ineligible", "disease_hierarchy_not_relevant"]
TRIALS_ARMS = ["randwin"] + TRIALS_MESH_ARMS
TRIALS_PRIMARY_O = "disease_exact_not_relevant"
GO_ARMS = [f"go_{a}_{m}" for a in ("P", "F", "C", "A") for m in ("exact", "ancestor", "simgic")]
PROT_ARMS = ["randwin"] + GO_ARMS

# Model-draw streams for the new populations (plan §8.3); query draws are the paper's.
MODEL_DRAW_SEED = {"trec2022": [31415, 2022, 9101], "published": [31415, 1, 9101], "huri": [31415, 3, 9101]}

PINS_TRIALS = ROOT / "results/m3_baselines/_inputs/trials/pins_r2.json"
PINS_GO = ROOT / "results/go_ppi_fusion_confirm/pins_r3.json"
TRIALS_STORED = ROOT / "results/m3_baselines/_inputs/trials/scores/2022/all"
TRIALS_TRAINED_TREE = Path("/tmp/trials_tar/x/results/trials_fusion_confirm/scores")
GO_STORED_A = ROOT / "results/m3_baselines/_inputs/go_ppi/scores/A/all"
GO_STORED_HURI = ROOT / "results/m3_baselines/_inputs/go_ppi/scores/huri/all"
APUB_DIR = INPUTS / "apub" / "all"
TRIALS_ANALYSIS_REF = ROOT / "results/m3_baselines/_inputs/trials/analysis.json"
GO_ANALYSIS_REF = ROOT / "results/go_ppi_fusion_confirm/analysis.json"
RANK_EXTRA_REF = ROOT / "results/trials_rank_extra/trials_rank_extra.json"

EVAL_CODE = ["trials_domain/fusion_confirm.py", "go_ppi_domain/fusion_confirm.py",
             "scripts/trials_fusion_confirm/analyze.py", "scripts/trials_fusion_confirm/score.py",
             "scripts/go_ppi_fusion_confirm/analyze.py", "scripts/go_ppi_fusion_confirm/score.py",
             "scripts/evaluate_publication_fusion.py", "run_phase1_embedding_evaluation.py",
             "scripts/trials_rank_extra/trials_rank_extra.py", "go_ppi_fusion/fusion.py",
             "go_ppi_fusion/metrics.py", "scripts/m3_baselines/common.py"]


def run_name(domain: str, arm: str, seed: int) -> str:
    return f"trials_{arm}_f100_s{seed}" if domain == "trials" else f"go_ppi_{arm}_f100_s{seed}"


def family(domain: str) -> str:
    return TRIALS_FAMILY if domain == "trials" else GO_FAMILY


def ckpt_path(domain: str, arm: str, seed: int) -> Path:
    return CKPT_DIR / family(domain) / run_name(domain, arm, seed) / "best_checkpoint.pt"


def meta_dir(domain: str, arm: str, seed: int) -> Path:
    return HFR / family(domain) / run_name(domain, arm, seed)


def eval_code_hashes() -> Dict[str, str]:
    return {p: sha256_file(ROOT / p) for p in EVAL_CODE}


def load_module(rel: str, name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def read_json(p) -> Any:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def env_ok() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0")
    if "/.venv/" not in sys.executable:
        raise SystemExit(f"use the project .venv/bin/python, not {sys.executable}")


def require_gate() -> Dict[str, Any]:
    g = OUT / "gate.json"
    if not g.exists():
        raise SystemExit("gate.json missing: run gate.py first")
    d = read_json(g)
    if not d.get("passed"):
        raise SystemExit("reproduction gate has not passed; refusing to touch any test set")
    return d


def checkpoint_records(domain: str, arms: List[str]) -> List[Dict[str, Any]]:
    """best_checkpoint.pt of each member run: sha256 (download manifest), best epoch and validation loss."""
    man = read_json(INPUTS / "manifest.json")
    sha = {f["path"]: f["sha256"] for f in man["files"]}
    out = []
    for arm in arms:
        for s in SEEDS:
            r = run_name(domain, arm, s)
            b = man["best_checkpoint"][r]
            out.append({"run": r, "sha256": sha[f"{family(domain)}/{r}/best_checkpoint.pt"], "best_epoch": b["epoch"],
                        "val_loss": b["val_loss"]})
    return out


def refuse_rerun(dirs: List[Path], reason) -> List[Dict[str, Any]]:
    """Single test evaluation per arm x cohort: a second run needs an explicit, logged reason."""
    reruns: List[Dict[str, Any]] = []
    for d in dirs:
        if (d / "analysis.json").exists():
            if not reason:
                raise SystemExit(f"{d}/analysis.json exists: test already evaluated; pass --rerun-reason")
            ri = d / "run_info.json"
            if ri.exists():
                reruns = read_json(ri).get("reruns", [])
    if reason:
        reruns.append({"utc": utc(), "reason": reason})
    return reruns
