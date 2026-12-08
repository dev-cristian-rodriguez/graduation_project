from rag_assistant.evaluation import metrics as m


def _answer(pages, abstained=False, cited=None, total=100.0):
    return {
        "abstained": abstained,
        "retrieved": [{"chunk_id": f"doc#p{p}-1", "score": 10.0 - i} for i, p in enumerate(pages)],
        "citations": [{"chunk_id": f"doc#p{p}-1"} for p in (cited or [])],
        "latencies_ms": {"total": total, "retrieval": 1.0},
    }


def test_retrieval_metrics():
    assert m.reciprocal_rank([4, 2, 9], [2]) == 0.5
    assert m.hit_at_k([4, 2, 9], [9], 2) == 0.0
    assert m.recall_at_k([4, 2, 9], [2, 9, 11], 3) == 2 / 3


def test_compute_summary():
    cases = [
        {"type": "answerable", "document": "doc", "expected_pages": [2]},
        {"type": "answerable", "document": "doc", "expected_pages": [5]},
        {"type": "unsupported", "expected_pages": []},
        {"type": "unsupported", "expected_pages": []},
    ]
    answers = [
        _answer([2, 3], cited=[2]),
        _answer([1, 5], cited=[1]),
        _answer([7], abstained=True),
        _answer([8], cited=[8]),
    ]
    s = m.compute(cases, answers, k=2)
    assert s["retrieval"]["hit@1"] == 0.5
    assert s["retrieval"]["mrr"] == 0.75
    assert s["abstention"]["precision"] == 1.0 and s["abstention"]["recall"] == 0.5
    assert s["answerable_coverage"] == 1.0
    assert s["citations"]["citation_precision"] == 0.5


def test_threshold_sweep():
    cases = [{"type": "answerable"}, {"type": "unsupported"}]
    answers = [{"retrieved": [{"score": 9.0}]}, {"retrieved": [{"score": 3.0}]}]
    row = m.threshold_sweep(cases, answers, [5.0])[0]
    assert row["threshold"] == 5.0 and row["f1"] == 1.0
