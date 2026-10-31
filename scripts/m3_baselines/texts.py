"""Text and sequence sources for the M3 post hoc baselines (read-only).

Trials: patient views from preprocess/trec_ct/topics.jsonl, trial views from
preprocess/trec_ct/trials.jsonl (both ``encoder_view.strip()``, the text that
``content_to_text`` returns for a non-empty ``encoder_view``). Proteins: masked per-protein
views from preprocess/go_withholding/converted/proteins.jsonl; sequences from STRING v12.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Dict, List, Tuple

from common import GOPPI_IN, ROOT

TOPICS = ROOT / "preprocess/trec_ct/topics.jsonl"
TRIALS = ROOT / "preprocess/trec_ct/trials.jsonl"
PROTEINS = ROOT / "preprocess/go_withholding/converted/proteins.jsonl"
INFO = ROOT / "dataset/go_ppi/bulk/9606.protein.info.v12.0.txt.gz"
FASTA = GOPPI_IN / "9606.protein.sequences.v12.0.fa.gz"


def _jsonl(p):
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def topic_views() -> Dict[str, str]:
    return {r["topic_id"]: r["encoder_view"].strip() for r in _jsonl(TOPICS)}


def trial_views() -> Dict[str, str]:
    return {r["nct_id"]: r["encoder_view"].strip() for r in _jsonl(TRIALS)}


def protein_views() -> Dict[str, str]:
    return {r["protein_id"]: r["encoder_view"].strip() for r in _jsonl(PROTEINS)}


def trial_title_rest(view: str) -> Tuple[str, str]:
    """MedCPT article input: title = first line without the 'Trial: ' prefix, rest = other lines."""
    first, _, rest = view.partition("\n")
    title = first[len("Trial: "):] if first.startswith("Trial: ") else first
    return title, rest


def protein_title_rest(view: str) -> Tuple[str, str]:
    """MedCPT article input for a protein view: title = gene symbol (text before the first ' — ')."""
    title, sep, rest = view.partition(" — ")
    return (title, rest) if sep else ("", view)


def protein_sequences() -> Tuple[Dict[str, str], Dict[str, str]]:
    """gene symbol -> STRING v12 sequence, and gene -> ENSP id."""
    import sys
    sys.path.insert(0, str(ROOT))
    from go_ppi_domain.data_converter import load_protein_info
    ensp2gene, _ = load_protein_info(INFO)
    seqs: Dict[str, str] = {}
    cur, buf = None, []
    with gzip.open(FASTA, "rt") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith(">"):
                if cur is not None:
                    seqs[cur] = "".join(buf)
                cur, buf = line[1:].split()[0], []
            else:
                buf.append(line)
    if cur is not None:
        seqs[cur] = "".join(buf)
    gene2ensp = {}
    for ensp, gene in ensp2gene.items():
        gene2ensp.setdefault(gene, ensp)
    out = {g: seqs[e] for g, e in gene2ensp.items() if e in seqs}
    return out, gene2ensp


def ordered(d: Dict[str, str]) -> Tuple[List[str], List[str]]:
    keys = sorted(d)
    return keys, [d[k] for k in keys]
