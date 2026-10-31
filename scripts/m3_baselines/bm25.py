"""Okapi BM25 (k1 = 0.9, b = 0.4; Anserini/Pyserini defaults), frozen specification of run plan f.1 step 2.

Tokens: lowercase, split on [^a-z0-9]+, drop Lucene's 33 English stopwords, nltk PorterStemmer.
idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5)) over the N documents of the index.
score(q, d) = sum over query tokens t (with multiplicity) of
              idf(t) * tf(t,d) * (k1 + 1) / (tf(t,d) + k1 * (1 - b + b * |d| / avgdl)),
|d| = token count after stopword removal and stemming.
"""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from typing import Dict, List, Sequence

import numpy as np
import scipy.sparse as sp

K1, B = 0.9, 0.4
STOP = frozenset("a an and are as at be but by for if in into is it no not of on or such that the their then "
                 "there these they this to was will with".split())
assert len(STOP) == 33
SPLIT = re.compile(r"[^a-z0-9]+")
SPEC = {"k1": K1, "b": B, "variant": "Okapi BM25 (not BM25+)", "lowercase": True, "split": "[^a-z0-9]+",
        "stopwords": sorted(STOP), "stemmer": "nltk PorterStemmer() default mode",
        "idf": "ln(1 + (N - df + 0.5)/(df + 0.5))", "query_tf": "multiplicity"}

_stemmer = None


@lru_cache(maxsize=None)
def _stem(w: str) -> str:
    global _stemmer
    if _stemmer is None:
        from nltk.stem import PorterStemmer
        _stemmer = PorterStemmer()
    return _stemmer.stem(w)


def tokenize(text: str) -> List[str]:
    return [_stem(w) for w in SPLIT.split(text.lower()) if w and w not in STOP]


class BM25:
    def __init__(self, docs: Sequence[str], k1: float = K1, b: float = B):
        toks = [tokenize(d) for d in docs]
        self.vocab: Dict[str, int] = {}
        rows, cols, vals = [], [], []
        dl = np.zeros(len(toks))
        for i, t in enumerate(toks):
            c = Counter(t)
            dl[i] = len(t)
            for w, n in c.items():
                j = self.vocab.setdefault(w, len(self.vocab))
                rows.append(i); cols.append(j); vals.append(n)
        tf = sp.csr_matrix((np.asarray(vals, float), (rows, cols)), shape=(len(toks), len(self.vocab)))
        N = len(toks)
        df = np.bincount(np.asarray(cols), minlength=len(self.vocab)).astype(float)
        self.idf = np.log(1 + (N - df + 0.5) / (df + 0.5))
        self.avgdl = float(dl.mean())
        norm = k1 * (1 - b + b * dl / self.avgdl)                    # per document
        tfc = tf.tocoo()
        w = self.idf[tfc.col] * tfc.data * (k1 + 1) / (tfc.data + norm[tfc.row])
        self.W = sp.csr_matrix((w, (tfc.row, tfc.col)), shape=tf.shape)  # doc x term weights
        self.N, self.dl = N, dl

    def query_vector(self, text: str) -> np.ndarray:
        q = np.zeros(len(self.vocab))
        for w in tokenize(text):
            j = self.vocab.get(w)
            if j is not None:
                q[j] += 1
        return q

    def scores(self, text: str) -> np.ndarray:
        """BM25 score of the query against every indexed document (float64)."""
        return np.asarray(self.W @ self.query_vector(text)).ravel()
