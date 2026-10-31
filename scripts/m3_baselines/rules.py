"""Fixed reading rule and strength tiers of the M3 run plan (f.0), shared by both domains.

Fixed before any new result was computed; descriptive and uncorrected.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

BOUND = 0.01


def reading_label(delta: Dict[str, Any], gain: Optional[Dict[str, Any]]) -> str:
    """delta = Δ fused − text on the same baseline; gain = Δ_baseline − Δ_MPNet-zero-shot."""
    lo, hi = delta["ci95"]
    lo90, hi90 = delta["ci90"]
    if lo > 0:
        if gain is None:
            return "survives"
        return "survives" if gain["ci95"][1] >= 0 else "shrinks"
    if hi < 0:
        return "harms"
    if -BOUND <= lo90 and hi90 <= BOUND and lo <= 0 <= hi:
        return "vanishes"
    return "inconclusive"


def strength_tier(text_minus_mpnet_pooled: Dict[str, Any], text_level_pooled: float,
                  trained_level_pooled: float) -> str:
    if text_minus_mpnet_pooled["ci95"][0] > 0:
        if text_level_pooled > trained_level_pooled:
            return "stronger than every existing text model"
        return "stronger than MPNet zero-shot only"
    return "not stronger"


RULE_TEXT = (
    "Reading rule (fixed before running; per metric, Δ = fused − text on the same baseline, gain contrast = "
    "Δ_baseline − Δ_MPNet zero-shot): survives = Δ 95% CI LB > 0 and gain-contrast 95% UB ≥ 0; shrinks = Δ 95% "
    "LB > 0 and gain-contrast 95% UB < 0; vanishes = Δ 90% CI within [−0.01, +0.01] and Δ 95% CI contains 0; "
    "harms = Δ 95% UB < 0; inconclusive = otherwise.")
TIER_TEXT = (
    "Strength tier: 'stronger than every existing text model' = (baseline − MPNet zero-shot) text pooled AUC 95% "
    "CI LB > 0 and the baseline's text pooled AUC is above the trained MPNet head's level; 'stronger than MPNet "
    "zero-shot only' = the first condition only; 'not stronger' otherwise.")
