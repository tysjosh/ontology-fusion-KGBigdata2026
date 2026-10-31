"""Shared paths, labels and helpers for the M3 post hoc baseline runs.

POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.
Nothing here modifies the confirmatory code or results; it only reads them.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any, Dict

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "m3_baselines"
INPUTS = OUT / "_inputs"
TRIALS_IN = INPUTS / "trials"
GOPPI_IN = INPUTS / "go_ppi"
EMB = OUT / "cache"
POST_HOC_LABEL = "POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected"

MODELS = {
    "mpnet": ("sentence-transformers/all-mpnet-base-v2", "e8c3b32edf5434bc2275fc9bab85f82640a19130"),
    "spubmedbert": ("pritamdeka/S-PubMedBert-MS-MARCO", "96786c7024f95c5aac7f2b9a18086c7b97b23036"),
    "medcpt_query": ("ncbi/MedCPT-Query-Encoder", "d83a36cc6b8e3a5c5e9d9d6ba156808c1643dcbc"),
    "medcpt_article": ("ncbi/MedCPT-Article-Encoder", "d05a736da4bb84ee4057b7f7999485be6ed85465"),
    "esm2_150m": ("facebook/esm2_t30_150M_UR50D", "a695f6045e2e32885fa60af20c13cb35398ce30c"),
    "esm2_35m": ("facebook/esm2_t12_35M_UR50D", "6fbf070e65b0b7291e7bbcd451118c216cff79d8"),
}

TRIALS_GROUPS = ["2022/all"] + [f"2021/fold_{k}" for k in range(5)]
GOPPI_GROUPS = ["A/all"] + [f"B/fold_{k}" for k in range(5)] + ["huri/all"]


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_arr(a: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def lib_versions() -> Dict[str, str]:
    out = {"python": sys.version.split()[0], "platform": platform.platform(), "numpy": np.__version__}
    for m in ("torch", "transformers", "sentence_transformers", "scipy", "nltk"):
        try:
            out[m] = __import__(m).__version__
        except Exception:  # pragma: no cover
            pass
    return out


def model_path(key: str) -> str:
    """Local snapshot path of a pinned model (downloaded in setup)."""
    from huggingface_hub import snapshot_download
    repo, rev = MODELS[key]
    return snapshot_download(repo, revision=rev)


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=_default) + "\n", encoding="utf-8")


def _default(o):
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    raise TypeError(type(o))


def strip_T(obj):
    if isinstance(obj, dict):
        return {k: strip_T(v) for k, v in obj.items() if k != "_T"}
    if isinstance(obj, (list, tuple)):
        return [strip_T(v) for v in obj]
    return obj


def env_ok() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0")
