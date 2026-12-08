from rag_assistant.models import SearchResult
from rag_assistant.retrieval.bm25 import BM25Retriever
from rag_assistant.retrieval.hybrid import HybridRetriever, reciprocal_rank_fusion
from rag_assistant.retrieval.text import tokenize


def test_tokenize_normalizes_accents_plurals_and_stop_words():
    assert tokenize("¿Cuántos créditos académicos?") == tokenize("cuanto credito academico")
    assert "de" not in tokenize("la nota de grado")


def test_bm25_finds_the_right_chunk(chunks):
    retriever = BM25Retriever(threshold=1.0)
    retriever.index(chunks)
    results, has_evidence = retriever.retrieve("¿Cuántas horas dura la práctica empresarial?", 3)
    assert has_evidence
    assert "700 horas" in results[0].chunk.text
    assert [r.rank for r in results] == list(range(1, len(results) + 1))


def test_bm25_without_matches_has_no_evidence(chunks):
    retriever = BM25Retriever(threshold=1.0)
    retriever.index(chunks)
    results, has_evidence = retriever.retrieve("horario biblioteca cafetería", 3)
    assert results == [] and not has_evidence


def test_rrf_rewards_chunks_in_both_rankings(chunks):
    a, b, c = chunks[:3]
    first = [SearchResult(a, 9, 1), SearchResult(b, 5, 2)]
    second = [SearchResult(b, 0.9, 1), SearchResult(c, 0.8, 2)]
    fused = reciprocal_rank_fusion([first, second], k=60)
    assert fused[0][0].id == b.id
    assert abs(fused[0][1] - (1 / 62 + 1 / 61)) < 1e-12


class _Fixed:
    """Test retriever with a fixed answer."""

    def __init__(self, results, passes):
        self.results, self.passes = results, passes

    def index(self, chunks):
        pass

    def search(self, query, k):
        return self.results[:k]

    def passes_threshold(self, results):
        return self.passes


def test_hybrid_any_mode_needs_one_component_with_evidence(chunks):
    a, b = chunks[:2]
    hybrid = HybridRetriever([_Fixed([SearchResult(a, 1, 1)], False), _Fixed([SearchResult(b, 1, 1)], True)])
    results, has_evidence = hybrid.retrieve("x", 5)
    assert has_evidence and len(results) == 2
    single = HybridRetriever([_Fixed([SearchResult(a, 1, 1)], False)])
    assert single.retrieve("x", 5)[1] is False


def test_hybrid_all_mode_needs_evidence_from_every_component(chunks):
    a, b = chunks[:2]
    hybrid = HybridRetriever([_Fixed([SearchResult(a, 1, 1)], False), _Fixed([SearchResult(b, 1, 1)], True)], evidence="all")
    assert hybrid.retrieve("x", 5)[1] is False
