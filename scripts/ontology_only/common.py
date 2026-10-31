"""Shared paths, labels and helpers for the post hoc ontology-only ranking baseline.

POST HOC: ontology-only ranking (score = φ(q, c), the w = 1 end of the fusion, no text);
not preregistered; descriptive, uncorrected. Reads the stored confirmed score exports and
calls the confirmed metric and bootstrap functions unchanged; writes only under
results/ontology_only/.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ontology_only"
M3_IN = ROOT / "results" / "m3_baselines" / "_inputs"
GOPPI_IN = M3_IN / "go_ppi"
TRIALS_IN = M3_IN / "trials"
POST_HOC_LABEL = ("POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); "
                  "not preregistered; descriptive, uncorrected")
TIE_SEEDS = (0, 1, 2, 3, 4)


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def lib_versions() -> Dict[str, str]:
    out = {"python": sys.version.split()[0], "platform": platform.platform(), "numpy": np.__version__}
    try:
        import scipy
        out["scipy"] = scipy.__version__
    except Exception:  # pragma: no cover
        pass
    return out


def _default(o):
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, tuple)):
        return list(o)
    raise TypeError(type(o))


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=_default) + "\n", encoding="utf-8")


def strip_T(obj):
    if isinstance(obj, dict):
        return {k: strip_T(v) for k, v in obj.items() if k != "_T"}
    if isinstance(obj, (list, tuple)):
        return [strip_T(v) for v in obj]
    return obj


def env_ok() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        raise SystemExit("set PYTHONHASHSEED=0")


def refuse_rerun(paths: Sequence[Path], reason) -> None:
    """Each test set is evaluated once; a second evaluation needs an explicit, recorded reason."""
    done = [p for p in paths if p.exists()]
    if done and not reason:
        raise SystemExit(f"{done[0]} exists: test already evaluated; pass --rerun-reason")


def tie_stats(phi: np.ndarray, grades: np.ndarray, queries: np.ndarray, scored: np.ndarray = None) -> Dict[str, Any]:
    """Per query: share of candidates with φ = 0, share of grade-2 candidates with φ = 0, and share of
    candidates whose ranked score (``scored``, default φ) equals at least one other candidate's in the same query."""
    phi, grades, queries = np.asarray(phi, float), np.asarray(grades), np.asarray(queries).astype(str)
    sc = phi if scored is None else np.asarray(scored, float)
    z, zp, tied = [], [], []
    for q in np.unique(queries):
        m = queries == q
        s, g = phi[m], grades[m]
        z.append(float(np.mean(s == 0)))
        if (g == 2).any():
            zp.append(float(np.mean(s[g == 2] == 0)))
        _, inv, cnt = np.unique(sc[m], return_inverse=True, return_counts=True)
        tied.append(float(np.mean(cnt[inv] > 1)))
    z, zp, tied = map(np.asarray, (z, zp, tied))
    return {"n_queries": int(len(z)), "n_pairs": int(len(phi)),
            "phi0_share_mean_over_queries": float(z.mean()), "phi0_share_median": float(np.median(z)),
            "phi0_share_min": float(z.min()), "phi0_share_max": float(z.max()),
            "phi0_share_pooled_pairs": float(np.mean(phi == 0)),
            "queries_all_phi0": int(np.sum(z == 1.0)),
            "phi0_share_of_grade2_mean_over_queries": float(zp.mean()) if len(zp) else None,
            "phi0_share_by_grade_pooled": {str(k): float(np.mean(phi[grades == k] == 0)) for k in (0, 1, 2)
                                           if (grades == k).any()},
            "tied_share_mean_over_queries": float(tied.mean())}


def tie_order_sensitivity(metric_fn: Callable[[np.ndarray], Dict[str, np.ndarray]], n: int, grades: np.ndarray,
                          official: Dict[str, np.ndarray], rank_metrics: Sequence[str],
                          auc_metrics: Sequence[str]) -> Dict[str, Any]:
    """The paper's ranking metrics break score ties by file order (stable sort). ``metric_fn(perm)`` re-runs
    the unchanged metric function on the file rows reordered by ``perm``. Reported (point levels only):
    pessimistic (lower grades first within ties), optimistic (higher grades first), and the mean of five
    random file orders. AUC metrics are rank-average tie-aware and must not change."""
    grades = np.asarray(grades)
    orders = {"pessimistic_low_grade_first": np.argsort(grades, kind="stable"),
              "optimistic_high_grade_first": np.argsort(-grades, kind="stable")}
    res = {k: metric_fn(p) for k, p in orders.items()}
    rnd = [metric_fn(np.random.default_rng(s).permutation(n)) for s in TIE_SEEDS]
    lv = lambda v: float(np.nanmean(v))  # noqa: E731
    out = {"file_order_official": {m: lv(official[m]) for m in rank_metrics}}
    for k, r in res.items():
        out[k] = {m: lv(r[m]) for m in rank_metrics}
    out["random_file_order_mean_5"] = {m: float(np.mean([lv(r[m]) for r in rnd])) for m in rank_metrics}
    out["random_file_order_sd_5"] = {m: float(np.std([lv(r[m]) for r in rnd])) for m in rank_metrics}
    worst = 0.0
    for r in list(res.values()) + rnd:
        for m in auc_metrics:
            a, b = np.asarray(r[m]), np.asarray(official[m])
            fin = np.isfinite(b)
            worst = max(worst, float(np.max(np.abs(a[fin] - b[fin]))) if fin.any() else 0.0)
    out["auc_max_abs_change_under_reordering"] = worst
    out["seeds"] = list(TIE_SEEDS)
    return out


def fmt(s: Dict[str, Any], d: int = 3) -> str:
    lo, hi = s["ci95"]
    return f"{s['point']:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def fmtd(s: Dict[str, Any], d: int = 3) -> str:
    lo, hi = s["ci95"]
    return f"{s['point']:+.{d}f} [{lo:+.{d}f}, {hi:+.{d}f}]"
