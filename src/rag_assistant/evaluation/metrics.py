"""Retrieval, abstention, citation and latency metrics (no dependencies)."""

from __future__ import annotations

import statistics


def _page(chunk_id: str) -> int:
    return int(chunk_id.partition("#p")[2].split("-")[0])


def retrieved_pages(answer: dict, document: str | None) -> list[int]:
    pages = []
    for r in answer["retrieved"]:
        doc = r["chunk_id"].partition("#p")[0]
        pages.append(-1 if document and doc != document else _page(r["chunk_id"]))
    return pages


def hit_at_k(retrieved: list[int], expected: list[int], k: int) -> float:
    return 1.0 if set(retrieved[:k]) & set(expected) else 0.0


def recall_at_k(retrieved: list[int], expected: list[int], k: int) -> float:
    return len(set(retrieved[:k]) & set(expected)) / len(set(expected)) if expected else 0.0


def reciprocal_rank(retrieved: list[int], expected: list[int]) -> float:
    for i, page in enumerate(retrieved, 1):
        if page in expected:
            return 1.0 / i
    return 0.0


def precision_recall_f1(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": p, "recall": r, "f1": f1}


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=100, method="inclusive")[int(q) - 1]


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def compute(cases: list[dict], answers: list[dict], k: int) -> dict:
    """`cases` and `answers` are aligned by position."""
    supported = [(c, a) for c, a in zip(cases, answers) if c["type"] != "unsupported"]
    answerable = [(c, a) for c, a in zip(cases, answers) if c["type"] == "answerable"]

    retrieval = {"hit@1": [], f"hit@{k}": [], f"recall@{k}": [], "mrr": []}
    for c, a in supported:
        pages = retrieved_pages(a, c.get("document"))
        retrieval["hit@1"].append(hit_at_k(pages, c["expected_pages"], 1))
        retrieval[f"hit@{k}"].append(hit_at_k(pages, c["expected_pages"], k))
        retrieval[f"recall@{k}"].append(recall_at_k(pages, c["expected_pages"], k))
        retrieval["mrr"].append(reciprocal_rank(pages, c["expected_pages"]))

    # Abstention: positive class = "the system had to abstain" (unsupported question).
    tp = sum(1 for c, a in zip(cases, answers) if c["type"] == "unsupported" and a["abstained"])
    fn = sum(1 for c, a in zip(cases, answers) if c["type"] == "unsupported" and not a["abstained"])
    fp = sum(1 for _, a in supported if a["abstained"])

    # Citations: of what the system cited on supported questions, how much comes from an expected page?
    cited_total = cited_ok = 0
    correct_citation = []
    for c, a in supported:
        if a["abstained"]:
            continue
        cited_pages = [_page(x["chunk_id"]) for x in a["citations"]]
        cited_total += len(cited_pages)
        cited_ok += sum(1 for p in cited_pages if p in c["expected_pages"])
        correct_citation.append(1.0 if set(cited_pages) & set(c["expected_pages"]) else 0.0)

    total = [a["latencies_ms"].get("total", 0.0) for a in answers]
    generation = [a["latencies_ms"]["generation"] for a in answers if "generation" in a["latencies_ms"]]
    retrieval_ms = [a["latencies_ms"].get("retrieval", 0.0) for a in answers]

    summary = {
        "n_questions": len(cases),
        "retrieval": {m: mean(v) for m, v in retrieval.items()},
        "abstention": {**precision_recall_f1(tp, fp, fn), "true_positives": tp, "false_positives": fp, "false_negatives": fn},
        "answerable_coverage": mean([0.0 if a["abstained"] else 1.0 for _, a in answerable]),
        "citations": {
            "citation_precision": cited_ok / cited_total if cited_total else 0.0,
            "answers_with_correct_citation": mean(correct_citation),
        },
        "latency_ms": {
            "total_p50": percentile(total, 50),
            "total_p95": percentile(total, 95),
            "retrieval_p50": percentile(retrieval_ms, 50),
            "generation_p50": percentile(generation, 50),
        },
    }
    verdicts = [a["judgement"] for a in answers if a.get("judgement")]
    if verdicts:
        summary["judge"] = {
            "n": len(verdicts),
            "faithfulness": mean([1.0 if v["faithful"] else 0.0 for v in verdicts]),
            "correctness": mean([{"correct": 1.0, "partial": 0.5}.get(v["correctness"], 0.0) for v in verdicts]),
        }
    return summary


def threshold_sweep(cases: list[dict], answers: list[dict], thresholds: list[float]) -> list[dict]:
    """Abstention F1 if only guard 1 were used with each threshold (calibration, no LLM)."""
    rows = []
    for threshold in thresholds:
        tp = fp = fn = 0
        for c, a in zip(cases, answers):
            best = a["retrieved"][0]["score"] if a["retrieved"] else 0.0
            would_abstain = best < threshold
            should_abstain = c["type"] == "unsupported"
            tp += would_abstain and should_abstain
            fp += would_abstain and not should_abstain
            fn += (not would_abstain) and should_abstain
        rows.append({"threshold": threshold, **precision_recall_f1(tp, fp, fn)})
    return rows
