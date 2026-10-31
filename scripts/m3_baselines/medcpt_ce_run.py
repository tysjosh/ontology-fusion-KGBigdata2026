#!/usr/bin/env python3
"""MedCPT cross-encoder as a zero-shot TREC-CT re-ranker through the unchanged M3 trials runner (POST HOC, P1-2b).

POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.

trials_run.py is imported, not edited: this file registers the baseline "medcpt_ce" and a Scorer
whose text score for a (patient, trial) pair is the cached cross-encoder logit
(cache/medcpt_ce_trials, written by medcpt_ce_score.py). Pools, weight grid, validation-nDCG@10
selection, query bootstrap, single test evaluation and the MPNet zero-shot comparison are those of
trials_run.main. Outputs: results/m3_baselines/medcpt_ce_trec2022/ and medcpt_ce_trec2021cv/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import medcpt_ce_score as CS  # noqa: E402  (registers MODELS["medcpt_ce"])
import trials_run as TR  # noqa: E402

TR.BASELINES["medcpt_ce"] = {"name": "MedCPT cross-encoder, zero-shot", "models": ["medcpt_ce"],
                             "score": "cross-encoder relevance logit of [patient view, trial title. rest], max_length 512"}


class CEScorer(TR.Scorer):
    def __init__(self, baseline, run_info):
        super().__init__(baseline, run_info)      # texts + pair/view alignment checks; no model branch
        d = CS.OUT_DIR
        S = np.load(d / "scores.npy").astype(np.float64)
        pairs = [tuple(x.split("\t")) for x in (d / "pairs.tsv").read_text(encoding="utf-8").split("\n")[:-1]]
        if len(pairs) != len(S):
            raise SystemExit("cross-encoder cache: pairs and scores differ in length")
        self.ce = {p: s for p, s in zip(pairs, S)}
        ci = json.loads((d / "info.json").read_text())
        run_info["ce_scores"] = ci
        run_info["device"] = ci["device_check"]

    def __call__(self, patients, ncts):
        return np.asarray([self.ce[(p, n)] for p, n in zip(patients.astype(str), ncts.astype(str))], dtype=np.float64)


TR.Scorer = CEScorer

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "--baseline", "medcpt_ce"] + sys.argv[1:]
    TR.main()
