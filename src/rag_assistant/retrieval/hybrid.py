"""Rank fusion with Reciprocal Rank Fusion (Cormack, Clarke & Büttcher, 2009)."""

from __future__ import annotations

from ..models import Chunk, SearchResult


def reciprocal_rank_fusion(rankings: list[list[SearchResult]], k: int = 60) -> list[tuple[Chunk, float]]:
    scores: dict[str, float] = {}
    by_id: dict[str, Chunk] = {}
    for ranking in rankings:
        for r in ranking:
            scores[r.chunk.id] = scores.get(r.chunk.id, 0.0) + 1.0 / (k + r.rank)
            by_id[r.chunk.id] = r.chunk
    order = sorted(scores, key=lambda i: scores[i], reverse=True)
    return [(by_id[i], scores[i]) for i in order]


class HybridRetriever:
    name = "hybrid"

    def __init__(self, components: list, rrf_k: int = 60, depth: int = 20, evidence: str = "any"):
        if evidence not in {"any", "all"}:
            raise ValueError("evidence must be 'any' or 'all'")
        self.components = components
        self.rrf_k = rrf_k
        self.depth = depth
        self.evidence = evidence

    def index(self, chunks: list[Chunk]) -> None:
        for component in self.components:
            component.index(chunks)

    def retrieve(self, query: str, k: int) -> tuple[list[SearchResult], bool]:
        rankings = [c.search(query, self.depth) for c in self.components]
        fused = reciprocal_rank_fusion(rankings, self.rrf_k)[:k]
        results = [SearchResult(chunk, score, rank) for rank, (chunk, score) in enumerate(fused, 1)]
        # RRF scores have no absolute scale: evidence is decided with each component's own
        # threshold ("any" = one is enough; "all" = more conservative, abstains more often).
        passed = [c.passes_threshold(r) for c, r in zip(self.components, rankings)]
        has_evidence = all(passed) if self.evidence == "all" else any(passed)
        return results, bool(results) and has_evidence

    def search(self, query: str, k: int) -> list[SearchResult]:
        return self.retrieve(query, k)[0]
