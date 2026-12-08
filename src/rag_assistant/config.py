"""Configuration of one experiment, read from a TOML file (see configs/)."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path


@dataclass
class Config:
    name: str = "C1-bm25-claude"
    description: str = ""
    language: str = "es"  # language of user-facing messages: "es" | "en"
    # Chunking
    chunk_size: int = 800  # characters
    chunk_overlap: int = 150
    # Retrieval: "bm25" | "dense" | "hybrid"
    retriever: str = "bm25"
    top_k: int = 5
    embedding_model: str = "intfloat/multilingual-e5-small"
    rrf_k: int = 60
    # Guard 1: minimum score needed to attempt an answer (each retriever has its own scale)
    bm25_threshold: float = 4.0
    dense_threshold: float = 0.80
    hybrid_evidence: str = "any"  # "any" | "all": which components must pass their threshold
    # Generation: "claude" | "extractive"
    generator: str = "claude"
    llm_model: str = "claude-opus-5-5"
    effort: str = "low"  # low | medium | high
    max_tokens: int = 2048
    # Paths
    corpus_dir: str = "data/corpus"
    index_dir: str = "data/indexes"
    query_log: str = "data/query_log.sqlite3"
    extra: dict = field(default_factory=dict)

    @classmethod
    def from_toml(cls, path: str | Path) -> "Config":
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
        # Sections ([chunking], [retrieval], ...) only group keys: flatten them.
        flat: dict = {}
        for key, value in data.items():
            if isinstance(value, dict):
                flat.update(value)
            else:
                flat[key] = value
        known = {f.name for f in fields(cls)}
        config = cls(**{k: v for k, v in flat.items() if k in known})
        config.extra = {k: v for k, v in flat.items() if k not in known}
        config.validate()
        return config

    def validate(self) -> None:
        if self.retriever not in {"bm25", "dense", "hybrid"}:
            raise ValueError(f"unknown retriever: {self.retriever}")
        if self.hybrid_evidence not in {"any", "all"}:
            raise ValueError(f"unknown hybrid_evidence: {self.hybrid_evidence}")
        if self.generator not in {"claude", "extractive"}:
            raise ValueError(f"unknown generator: {self.generator}")
        if self.language not in {"es", "en"}:
            raise ValueError(f"unsupported language: {self.language}")
        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        if self.top_k < 1:
            raise ValueError("top_k must be >= 1")
