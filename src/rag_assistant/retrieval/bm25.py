"""Okapi BM25 (Robertson & Zaragoza, 2009) implemented without dependencies."""

from __future__ import annotations

import math
from collections import Counter

from ..models import Chunk, SearchResult
from .text import tokenize


class BM25Retriever:
    name = "bm25"

    def __init__(self, k1: float = 1.5, b: float = 0.75, threshold: float = 4.0):
        self.k1, self.b, self.threshold = k1, b, threshold
        self.chunks: list[Chunk] = []
        self._term_freqs: list[Counter] = []
        self._lengths: list[int] = []
        self._idf: dict[str, float] = {}
        self._average_length = 0.0

    def index(self, chunks: list[Chunk]) -> None:
        self.chunks = list(chunks)
        self._term_freqs = [Counter(tokenize(c.text + " " + (c.article or ""))) for c in self.chunks]
        self._lengths = [sum(tf.values()) for tf in self._term_freqs]
        n = len(self._term_freqs)
        self._average_length = (sum(self._lengths) / n) if n else 0.0
        doc_freq: Counter = Counter()
        for tf in self._term_freqs:
            doc_freq.update(tf.keys())
        self._idf = {t: math.log(1 + (n - df + 0.5) / (df + 0.5)) for t, df in doc_freq.items()}

    def scores(self, query: str) -> list[float]:
        terms = tokenize(query)
        output = []
        for tf, length in zip(self._term_freqs, self._lengths):
            score = 0.0
            norm = self.k1 * (1 - self.b + self.b * length / (self._average_length or 1))
            for t in terms:
                f = tf.get(t)
                if f:
                    score += self._idf[t] * f * (self.k1 + 1) / (f + norm)
            output.append(score)
        return output

    def search(self, query: str, k: int) -> list[SearchResult]:
        scores = self.scores(query)
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [SearchResult(self.chunks[i], scores[i], rank) for rank, i in enumerate(order, 1) if scores[i] > 0]

    def passes_threshold(self, results: list[SearchResult]) -> bool:
        return bool(results) and results[0].score >= self.threshold

    def retrieve(self, query: str, k: int) -> tuple[list[SearchResult], bool]:
        results = self.search(query, k)
        return results, self.passes_threshold(results)
