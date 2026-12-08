"""Data structures shared by every module."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Page:
    """Text of one page (or logical section) of a source document."""

    number: int
    text: str


@dataclass(frozen=True)
class Document:
    id: str  # stable identifier (file name without extension)
    title: str
    path: str
    pages: tuple[Page, ...]


@dataclass(frozen=True)
class Chunk:
    """Indexable piece of text that keeps its origin."""

    id: str  # "<document>#p<page>-<n>"
    document_id: str
    document_title: str
    page: int
    text: str
    article: str | None = None  # e.g. "Artículo 7" (as written in the source document)
    paragraph: str | None = None  # e.g. "Parágrafo 5"
    chapter: str | None = None  # e.g. "Capítulo III"

    def reference(self) -> str:
        """Human-readable reference shown to the user."""
        parts = [self.document_title, f"p. {self.page}"]
        if self.article:
            parts.append(self.article + (f", {self.paragraph}" if self.paragraph else ""))
        return " — ".join(parts)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class SearchResult:
    """Retrieved chunk with its score and rank (1 = best)."""

    chunk: Chunk
    score: float
    rank: int


@dataclass(frozen=True)
class Citation:
    label: str  # "F1"
    chunk_id: str
    reference: str
    text: str


@dataclass
class Answer:
    question: str
    text: str
    citations: list[Citation] = field(default_factory=list)
    abstained: bool = False
    abstention_reason: str | None = None
    retrieved: list[SearchResult] = field(default_factory=list)
    latencies_ms: dict[str, float] = field(default_factory=dict)
    config_name: str = ""
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "text": self.text,
            "abstained": self.abstained,
            "abstention_reason": self.abstention_reason,
            "citations": [asdict(c) for c in self.citations],
            "retrieved": [
                {
                    "rank": r.rank,
                    "score": round(r.score, 4),
                    "chunk_id": r.chunk.id,
                    "reference": r.chunk.reference(),
                }
                for r in self.retrieved
            ],
            "latencies_ms": {k: round(v, 1) for k, v in self.latencies_ms.items()},
            "config_name": self.config_name,
            "warnings": self.warnings,
        }
