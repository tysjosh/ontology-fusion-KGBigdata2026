"""ESM-2 sequence batching and mean pooling for the post hoc protein-sequence scorer.

Length-sorted token batches (BOS/EOS included in the budget) and the mean of the
last hidden layer over residue positions.
"""
from __future__ import annotations

from typing import List, Sequence

import numpy as np


class FatalError(RuntimeError):
    """Input that cannot be embedded within the token budget."""


def length_batches(lengths: Sequence[int], budget: int) -> List[List[int]]:
    """Index batches sorted by length (stable), each with n * (max_len + 2) <= budget
    tokens (BOS/EOS included)."""
    order = sorted(range(len(lengths)), key=lambda i: (lengths[i], i))
    batches: List[List[int]] = []
    cur: List[int] = []
    for i in order:
        width = lengths[i] + 2
        if width > budget:
            raise FatalError(f"sequence of {lengths[i]} residues exceeds the token budget {budget}")
        if cur and (len(cur) + 1) * width > budget:
            batches.append(cur)
            cur = []
        cur.append(i)
    if cur:
        batches.append(cur)
    return batches


def residue_mask(attention_mask):
    """Attention mask with BOS (position 0) and EOS (last attended position) removed."""
    import torch
    m = attention_mask.clone()
    lengths = attention_mask.sum(dim=1)
    m[:, 0] = 0
    m[torch.arange(m.shape[0], device=m.device), lengths - 1] = 0
    return m


def mean_pool(hidden, attention_mask):
    """Mean of the last hidden layer over residue positions (float32)."""
    hidden = hidden.float()
    m = residue_mask(attention_mask).to(hidden.dtype).unsqueeze(-1)
    return (hidden * m).sum(dim=1) / m.sum(dim=1).clamp(min=1)


def embed_batch(model, tokenizer, seqs: Sequence[str], device: str) -> np.ndarray:
    import torch
    enc = tokenizer(list(seqs), padding=True, return_tensors="pt")
    enc = {k: v.to(device) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
    with torch.no_grad():
        hidden = model(**enc).last_hidden_state
    return mean_pool(hidden, enc["attention_mask"]).cpu().numpy().astype(np.float32)
