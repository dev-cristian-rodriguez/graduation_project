import os

from rag_assistant.generation import Generation
from rag_assistant.generation.extractive import ExtractiveGenerator
from rag_assistant.guards import cited_numbers, strip_invalid_citations, validate_citations
from rag_assistant.models import SearchResult
from rag_assistant.pipeline import Assistant, load_or_chunk
from rag_assistant.query_log import QueryLog
from rag_assistant.retrieval.bm25 import BM25Retriever

QUESTION = "¿Cuántas horas dura la práctica empresarial?"


def test_cited_numbers_in_several_formats():
    assert cited_numbers("A [F1]. B [F2][F1]. C [F3, F4] y [F5; 6]") == [1, 2, 3, 4, 5, 6]


def test_validate_citations_separates_missing_chunks(chunks):
    results = [SearchResult(c, 1.0, i) for i, c in enumerate(chunks[:2], 1)]
    valid, invalid = validate_citations("x [F1] y [F7]", results)
    assert [c.label for c in valid] == ["F1"] and invalid == [7]
    assert strip_invalid_citations("x [F1] y [F7].", invalid) == "x [F1] y ."


class FakeGenerator:
    name = "fake"

    def __init__(self, generation):
        self.generation = generation
        self.calls = 0

    def generate(self, question, results):
        self.calls += 1
        return self.generation


def _assistant(config, chunks, generation):
    generator = FakeGenerator(generation)
    assistant = Assistant(config, BM25Retriever(threshold=config.bm25_threshold), generator, QueryLog(":memory:"))
    assistant.load(chunks)
    return assistant, generator


def test_answer_with_valid_citations(config, chunks):
    assistant, _ = _assistant(config, chunks, Generation("Mínimo 700 horas [F1]."))
    answer = assistant.answer(QUESTION)
    assert not answer.abstained and answer.citations[0].label == "F1"
    assert "700 horas" in answer.citations[0].text
    assert {"retrieval", "generation", "total"} <= set(answer.latencies_ms)
    assert assistant.query_log.latest(1)[0]["question"] == QUESTION


def test_guard1_does_not_call_the_generator(config, chunks):
    assistant, generator = _assistant(config, chunks, Generation("should not be used [F1]"))
    answer = assistant.answer("horario de la cafetería")
    assert answer.abstained and answer.abstention_reason == "low_retrieval_score" and generator.calls == 0
    assert answer.text.startswith("No encontré")  # Spanish is the default language


def test_guard2_generator_declares_no_support(config, chunks):
    assistant, _ = _assistant(config, chunks, Generation("Falta el dato.", abstained=True, reason="model_no_support"))
    answer = assistant.answer(QUESTION)
    assert answer.abstained and answer.abstention_reason == "model_no_support" and "Falta el dato." in answer.text


def test_guard3_answer_without_valid_citations_is_discarded(config, chunks):
    assistant, _ = _assistant(config, chunks, Generation("Son 700 horas [F9]."))
    answer = assistant.answer(QUESTION)
    assert answer.abstained and answer.abstention_reason == "no_valid_citations"
    assert any("[9]" in w for w in answer.warnings)


def test_abstention_message_in_english(config, chunks):
    config.language = "en"
    assistant, _ = _assistant(config, chunks, Generation(""))
    assert assistant.answer("horario de la cafetería").text.startswith("I could not find")


def test_full_pipeline_with_corpus_on_disk(config):
    os.makedirs(config.corpus_dir)
    with open(os.path.join(config.corpus_dir, "regulation.txt"), "w", encoding="utf-8") as f:
        f.write("Artículo 9. La práctica empresarial no podrá ser inferior a 700 horas.\fArtículo 10. Seminario de profundización.")
    chunks = load_or_chunk(config)
    assert {c.page for c in chunks} == {1, 2}
    assistant = Assistant.from_config(config)
    answer = assistant.answer("¿Cuántas horas mínimas tiene la práctica empresarial?")
    assert not answer.abstained and answer.citations[0].reference.endswith("p. 1 — Artículo 9")
    # Second load: reuses the cached chunks.
    assert load_or_chunk(config) == chunks


def test_extractive_generator_cites_and_abstains_without_matches(chunks):
    # It only reads the top 3 results: order them as the retriever would.
    ordered = sorted(chunks, key=lambda c: "700 horas" not in c.text)
    results = [SearchResult(c, 1.0, i) for i, c in enumerate(ordered, 1)]
    generator = ExtractiveGenerator()
    output = generator.generate(QUESTION, results)
    assert not output.abstained and "700 horas" in output.text and "[F" in output.text
    assert generator.generate("cafetería biblioteca", results).abstained
