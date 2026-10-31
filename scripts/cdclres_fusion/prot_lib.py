"""Proteins-process imports: the paper's GO/PPI fusion, evaluation, weight-selection and bootstrap
code, imported unchanged, plus the unmasked published-split prepared files (A-pub path)."""
from __future__ import annotations

import sys
from typing import Any, Dict

import numpy as np

from common import GO_STORED_A, PINS_GO, ROOT, ckpt_path, read_json

sys.path.insert(0, str(ROOT))
from go_ppi_domain import fusion_confirm as fc  # noqa: E402

an = fc.load_script_module("scripts/go_ppi_fusion_confirm/analyze.py", "an_go")
sc = fc.load_script_module("scripts/go_ppi_fusion_confirm/score.py", "score_go")
ARMS = ["AZ-X", "AZ-S", "GZ-P"]
METRICS = fc.METRICS


def pins() -> Dict[str, Any]:
    return read_json(PINS_GO)


class Prepared:
    """Unmasked published validation/test files (frozen cache + published chunks), the exact
    A-pub scoring path of score.py (published_prepared)."""

    def __init__(self, pins_r3):
        self.ctx = sc.Ctx(None, need_isa=False)   # pins=None: no n_PMID or is_a index needed for text scoring
        prep = {s: {"dir": pins_r3["published_prepared_cache"][s]["dir"]} for s in ("validation", "test")}
        self.files = {s: sc.published_prepared(self.ctx, s, prep) for s in ("validation", "test")}
        self.ctx._frozen = None          # free the frozen cache
        for s, p in self.files.items():
            with np.load(GO_STORED_A / f"phis_{s}.npz", allow_pickle=False) as z:
                same = (np.array_equal(np.asarray(p["anchors"]).astype(str), z["anchors"].astype(str)) and
                        np.array_equal(np.asarray(p["partners"]).astype(str), z["partners"].astype(str)) and
                        np.array_equal(np.asarray(p["grades"]), z["grades"]))
            if not same:
                raise SystemExit(f"published {s} pair order differs from the stored phis")

    def text(self, split: str, arm: str, seed: int) -> np.ndarray:
        return fc.text_scores(self.files[split], ckpt_path("proteins", arm, seed), self.ctx.config)

    def protein_vectors(self, split: str) -> Dict[str, Dict[str, np.ndarray]]:
        """Per-protein MPNet vectors of the unmasked view, by side, taken from the prepared file."""
        p = self.files[split]
        out = {"anchor": {}, "partner": {}}
        for side, ids, ix in (("anchor", p["anchors"], p["left_index"]), ("partner", p["partners"], p["right_index"])):
            for pid, i in zip(ids, ix):
                v = p["base"][i]
                if pid in out[side] and not np.array_equal(out[side][pid], v):
                    raise SystemExit(f"{split}: protein {pid} has two different {side} embeddings")
                out[side][pid] = v
        return out


def lookup_scores(vecs, anchors, partners, arm: str, seed: int, config) -> np.ndarray:
    """Text score of (anchor, partner) pairs from per-protein vectors via fc.text_scores."""
    allv = {}
    for side in ("anchor", "partner"):
        for pid, v in vecs[side].items():
            if pid in allv and not np.array_equal(allv[pid], v):
                raise SystemExit(f"protein {pid}: anchor and partner embeddings differ")
            allv[pid] = v
    keys = sorted(set(anchors) | set(partners))
    missing = [k for k in keys if k not in allv]
    if missing:
        raise SystemExit(f"{len(missing)} proteins have no unmasked embedding (e.g. {missing[:5]}); HuRI aborted")
    pos = {k: i for i, k in enumerate(keys)}
    prep = {"base": np.stack([allv[k] for k in keys]), "embedding_dim": 768,
            "left_index": np.asarray([pos[a] for a in anchors]), "right_index": np.asarray([pos[b] for b in partners])}
    return fc.text_scores(prep, ckpt_path("proteins", arm, seed), config)
