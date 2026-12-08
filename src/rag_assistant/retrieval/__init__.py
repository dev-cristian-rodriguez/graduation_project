"""Retrievers: lexical (BM25), dense (embeddings) and hybrid (RRF).

All of them follow the `Retriever` protocol, so the rest of the system does not depend on
which one is used (ports and adapters).
"""

from __future__ import annotations

from typing import Protocol

from ..models import Chunk, SearchResult


class Retriever(Protocol):
    name: str

    def index(self, chunks: list[Chunk]) -> None: ...

    def retrieve(self, query: str, k: int) -> tuple[list[SearchResult], bool]:
        """Results, and whether there is enough evidence to attempt an answer (guard 1)."""
        ...
