"""Baseline without an LLM: builds the answer from the sentences of the retrieved chunks
that share the most terms with the question, citing their chunk. It cannot make up content,
but it does not synthesize either: it measures how much the LLM adds."""

from __future__ import annotations

import re

from ..models import SearchResult
from ..retrieval.text import tokenize
from . import Generation

SENTENCE_BREAK_RE = re.compile(r"(?<=[.;!?])\s+(?=[A-ZÁÉÍÓÚÑ\-–(¿¡])")


class ExtractiveGenerator:
    name = "extractive"

    def __init__(self, sentences: int = 2, chunks: int = 3):
        self.sentences = sentences
        self.chunks = chunks

    def generate(self, question: str, results: list[SearchResult]) -> Generation:
        query_terms = set(tokenize(question))
        candidates: list[tuple[float, int, str]] = []
        for i, r in enumerate(results[: self.chunks], 1):
            for sentence in SENTENCE_BREAK_RE.split(r.chunk.text):
                terms = set(tokenize(sentence))
                if not terms:
                    continue
                overlap = len(query_terms & terms) / (len(query_terms) or 1)
                # Slight preference for better-ranked chunks.
                candidates.append((overlap - 0.01 * i, i, sentence.strip()))
        candidates = [c for c in candidates if c[0] > 0]
        if not candidates:
            return Generation("", abstained=True, reason="extractive_no_match")
        chosen = sorted(candidates, reverse=True)[: self.sentences]
        return Generation(" ".join(f"{sentence} [F{i}]" for _, i, sentence in chosen))
