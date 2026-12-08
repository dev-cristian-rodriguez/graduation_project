"""Orchestration of the RAG flow: retrieve → (guard 1) → generate → (guards 2 and 3) → log."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from .chunking import chunk_document
from .config import Config
from .generation import Generator
from .guards import strip_invalid_citations, validate_citations
from .ingestion import SUPPORTED_EXTENSIONS, load_directory
from .messages import abstention_message
from .models import Answer, Chunk
from .query_log import QueryLog
from .retrieval.bm25 import BM25Retriever


def corpus_fingerprint(directory: str | Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(Path(directory).rglob("*")):
        if path.suffix.lower() in SUPPORTED_EXTENSIONS and not path.name.startswith("."):
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def load_or_chunk(config: Config, force: bool = False) -> list[Chunk]:
    """Chunks the corpus and caches the result; reuses it while the corpus does not change."""
    cache = Path(config.index_dir) / (
        f"chunks-{config.chunk_size}-{config.chunk_overlap}-{corpus_fingerprint(config.corpus_dir)}.json"
    )
    if cache.exists() and not force:
        return [Chunk(**d) for d in json.loads(cache.read_text(encoding="utf-8"))]
    chunks = [
        c
        for document in load_directory(config.corpus_dir)
        for c in chunk_document(document, config.chunk_size, config.chunk_overlap)
    ]
    if not chunks:
        formats = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise RuntimeError(f"No documents with text in {config.corpus_dir} (formats: {formats}).")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps([c.to_dict() for c in chunks], ensure_ascii=False, indent=1), encoding="utf-8")
    return chunks


def build_retriever(config: Config):
    bm25 = BM25Retriever(threshold=config.bm25_threshold)
    if config.retriever == "bm25":
        return bm25
    from .retrieval.dense import DenseRetriever

    dense = DenseRetriever(config.embedding_model, threshold=config.dense_threshold, cache_dir=config.index_dir)
    if config.retriever == "dense":
        return dense
    from .retrieval.hybrid import HybridRetriever

    return HybridRetriever([bm25, dense], rrf_k=config.rrf_k, evidence=config.hybrid_evidence)


def build_generator(config: Config) -> Generator:
    if config.generator == "extractive":
        from .generation.extractive import ExtractiveGenerator

        return ExtractiveGenerator()
    from .generation.claude import ClaudeGenerator

    return ClaudeGenerator(config.llm_model, config.effort, config.max_tokens)


class Assistant:
    def __init__(self, config: Config, retriever, generator: Generator, query_log: QueryLog | None = None):
        self.config = config
        self.retriever = retriever
        self.generator = generator
        self.query_log = query_log
        self.chunks: list[Chunk] = []

    @classmethod
    def from_config(cls, config: Config, log_queries: bool = True) -> "Assistant":
        log = QueryLog(config.query_log) if log_queries else None
        assistant = cls(config, build_retriever(config), build_generator(config), log)
        assistant.load(load_or_chunk(config))
        return assistant

    def load(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.retriever.index(chunks)

    def documents(self) -> list[dict]:
        summary: dict[str, dict] = {}
        for c in self.chunks:
            d = summary.setdefault(c.document_id, {"id": c.document_id, "title": c.document_title, "pages": 0, "chunks": 0})
            d["pages"] = max(d["pages"], c.page)
            d["chunks"] += 1
        return list(summary.values())

    def answer(self, question: str) -> Answer:
        question = question.strip()
        if not question:
            raise ValueError("The question is empty.")
        t0 = time.perf_counter()
        results, has_evidence = self.retriever.retrieve(question, self.config.top_k)
        t1 = time.perf_counter()
        answer = Answer(question=question, text="", retrieved=results, config_name=self.config.name)
        answer.latencies_ms["retrieval"] = (t1 - t0) * 1000

        if not has_evidence:  # Guard 1
            self._abstain(answer, "low_retrieval_score")
        else:
            generation = self.generator.generate(question, results)
            answer.latencies_ms["generation"] = (time.perf_counter() - t1) * 1000
            if generation.details and generation.details.get("warning"):
                answer.warnings.append(generation.details["warning"])
            if generation.abstained:  # Guard 2
                self._abstain(answer, generation.reason or "generator_no_support", generation.text)
            else:  # Guard 3
                citations, invalid = validate_citations(generation.text, results)
                text = generation.text
                if invalid:
                    answer.warnings.append(f"Removed citations to chunks that were not retrieved: {invalid}")
                    text = strip_invalid_citations(text, invalid)
                if not citations:
                    self._abstain(answer, "no_valid_citations")
                    answer.warnings.append("The generator answered without citing any retrieved chunk.")
                else:
                    answer.text, answer.citations = text, citations

        answer.latencies_ms["total"] = (time.perf_counter() - t0) * 1000
        if self.query_log:
            self.query_log.save(answer)
        return answer

    def _abstain(self, answer: Answer, reason: str, detail: str = "") -> None:
        answer.abstained = True
        answer.abstention_reason = reason
        answer.text = abstention_message(self.config.language, detail)
