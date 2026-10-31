"""Trials-process imports: the paper's TREC-CT fusion, evaluation, weight-selection and bootstrap
code, imported unchanged, plus the MRR/Recall@10 wrapper of trials_rank_extra.py (installed by
importing that module, exactly as the paper's rank-extra analysis and the M3 runner do)."""
from __future__ import annotations

import sys
from typing import Any, Dict, List

import numpy as np

from common import (PINS_TRIALS, ROOT, TRIALS_STORED, ckpt_path, load_module, read_json)

sys.path.insert(0, str(ROOT))
from trials_domain import fusion_confirm as fc  # noqa: E402

rx = load_module("scripts/trials_rank_extra/trials_rank_extra.py", "trials_rank_extra")
an = load_module("scripts/trials_fusion_confirm/analyze.py", "an_tr")
score = load_module("scripts/trials_fusion_confirm/score.py", "score_tr")
assert fc.per_patient_metrics is rx.ppm and tuple(fc.METRICS)[-2:] == ("rr", "r10")
ppm = rx.ppm
METRICS = tuple(fc.METRICS)
VARIANTS = ("hierarchy", "exact", "shuffled")


def pins() -> Dict[str, Any]:
    return read_json(PINS_TRIALS)


def prepared(pins_r2) -> Dict[str, Any]:
    """The paper's 2022 validation/test prepared files (frozen cache + published chunks)."""
    frozen = fc.load_frozen_cache(fc.ORIGINAL_CACHE_REL)
    pc = pins_r2["published_prepared_cache"]
    val = fc.load_split(pins_r2["cohort2022"]["validation"], frozen, published_chunk_dir=pc["validation_dir"])
    test = fc.load_split(pins_r2["cohort2022"]["test"], frozen, published_chunk_dir=pc["test_dir"])
    del frozen
    return {"validation": val, "test": test}


def stored_zeroshot():
    with np.load(TRIALS_STORED / "zeroshot.npz", allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def text(prep, arm: str, seed: int) -> np.ndarray:
    return fc.epf().text_scores(prep, ckpt_path("trials", arm, seed), score.load_config()).astype(np.float64)


def text_levels(d, patients: List[str], w: float):
    """Per-patient text-only and fused (hierarchy φ, validation global z, selected w) metrics:
    the M3 / trials_rank_extra levels path."""
    ts, ps = fc.zstats(d["validation_text"]), fc.zstats(d["validation_phi_hierarchy"])
    ttz, tpz = fc.zapply(d["test_text"], ts), fc.zapply(d["test_phi_hierarchy"], ps)
    return (ppm(ttz, d["test_grades"], d["test_patients"], patients),
            ppm(fc.fuse(ttz, tpz, w), d["test_grades"], d["test_patients"], patients))
