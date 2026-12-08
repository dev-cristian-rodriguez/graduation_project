"""Dense retrieval with multilingual embeddings (optional: `pip install -e '.[dense]'`).

Uses the "query: " / "passage: " prefixes that E5 models require (Wang et al., 2024).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from ..models import Chunk, SearchResult


class DenseRetriever:
    name = "dense"

    def __init__(self, model: str = "intfloat/multilingual-e5-small", threshold: float = 0.80, cache_dir: str | None = None):
        try:
            import numpy as np  # noqa: F401
            from sentence_transformers import SentenceTransformer
        except ImportError as e:  # pragma: no cover - depends on the environment
            raise RuntimeError("The dense retriever needs optional dependencies: pip install -e '.[dense]'") from e
        self.model_name = model
        self.model = SentenceTransformer(model)
        self.threshold = threshold
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.chunks: list[Chunk] = []
        self._matrix = None

    def _cache_path(self, chunks: list[Chunk]) -> Path | None:
        if not self.cache_dir:
            return None
        digest = hashlib.sha256((self.model_name + "".join(c.id + c.text for c in chunks)).encode()).hexdigest()[:16]
        return self.cache_dir / f"embeddings-{digest}.npy"

    def index(self, chunks: list[Chunk]) -> None:
        import numpy as np

        self.chunks = list(chunks)
        cache = self._cache_path(self.chunks)
        if cache and cache.exists():
            self._matrix = np.load(cache)
            return
        self._matrix = self.model.encode(
            [f"passage: {c.text}" for c in self.chunks], normalize_embeddings=True, show_progress_bar=False
        )
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache, self._matrix)

    def scores(self, query: str):
        vector = self.model.encode([f"query: {query}"], normalize_embeddings=True, show_progress_bar=False)[0]
        return self._matrix @ vector

    def search(self, query: str, k: int) -> list[SearchResult]:
        scores = self.scores(query)
        order = scores.argsort()[::-1][:k]
        return [SearchResult(self.chunks[i], float(scores[i]), rank) for rank, i in enumerate(order, 1)]

    def passes_threshold(self, results: list[SearchResult]) -> bool:
        return bool(results) and results[0].score >= self.threshold

    def retrieve(self, query: str, k: int) -> tuple[list[SearchResult], bool]:
        results = self.search(query, k)
        return results, self.passes_threshold(results)
