"""Reading rule of plan §8.4 (fixed before any result) and the replicate-difference helper.

Labels are assigned per metric, in this order (the first that matches applies):
  adds; larger gain                  Δ_O 95% LB > 0 and I 95% LB > 0
  adds; similar gain                 Δ_O 95% LB > 0, I 95% CI contains 0, I's 90% CI inside (−0.01, +0.01)
  adds; change in gain not detected  Δ_O 95% LB > 0 and I 95% UB ≥ 0
  overlaps, partly                   Δ_O 95% LB > 0 and I 95% UB < 0
  overlaps, fully                    Δ_O 90% CI inside (−0.01, +0.01), Δ_O 95% CI contains 0, Δ_R 95% LB > 0
  interferes                         Δ_O 95% UB < 0
  inconclusive                       otherwise
``equiv`` is the paper's equivalence function of the domain (trials fc.equivalence_state,
proteins fc.tost_state; bound 0.01 on the 90% CI).
"""
from __future__ import annotations

from typing import Any, Callable, Dict

import numpy as np

BOUND = 0.01


def label(dO: Dict[str, Any], dR: Dict[str, Any], I: Dict[str, Any], equiv: Callable[..., str]) -> str:
    lo, hi = dO["ci95"]
    ilo, ihi = I["ci95"]
    if lo > 0 and ilo > 0:
        return "adds; larger gain"
    if lo > 0 and ilo <= 0 <= ihi and equiv(I["ci90"][0], I["ci90"][1], BOUND) == "equivalent":
        return "adds; similar gain"
    if lo > 0 and ihi >= 0:
        return "adds; change in gain not detected"
    if lo > 0 and ihi < 0:
        return "overlaps, partly"
    if equiv(dO["ci90"][0], dO["ci90"][1], BOUND) == "equivalent" and lo <= 0 <= hi and dR["ci95"][0] > 0:
        return "overlaps, fully"
    if hi < 0:
        return "interferes"
    return "inconclusive"


def level_change(L: Dict[str, Any]) -> str:
    lo, hi = L["ci95"]
    if lo > 0:
        return "raise"
    if hi < 0:
        return "lower"
    return "no detectable change"


def diff_T(a: Dict[str, Any], b: Dict[str, Any], boot_p, ci) -> Dict[str, Any]:
    """a − b from two bootstrap replicate vectors drawn with independent model draws and shared query draws."""
    T = np.asarray(a["_T"]) - np.asarray(b["_T"])
    return {"point": float(a["point"] - b["point"]), "p": boot_p(T), "ci95": ci(T, 0.95), "ci90": ci(T, 0.90),
            "sd": float(np.nanstd(T)), "n_defined": [a["n_defined"], b["n_defined"]], "_T": T}
