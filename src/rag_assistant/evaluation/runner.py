"""Runs the evaluation set against one or more configurations and writes the report."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from ..config import Config
from ..generation import GenerationError
from ..pipeline import Assistant
from . import metrics


def load_cases(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def evaluate_config(config: Config, cases: list[dict], output: Path, judge=None, progress=print) -> dict:
    assistant = Assistant.from_config(config, log_queries=False)
    answers = []
    for i, case in enumerate(cases, 1):
        try:
            answer = assistant.answer(case["question"]).to_dict()
        except GenerationError as e:
            raise SystemExit(f"[{config.name}] Generation failed on {case['id']}: {e}") from e
        if judge:
            answer["judgement"] = judge.judge(case, answer)
        answer["id"] = case["id"]
        answer["type"] = case["type"]
        answers.append(answer)
        progress(f"  [{config.name}] {i}/{len(cases)} {case['id']} {'(abstained)' if answer['abstained'] else ''}")

    summary = metrics.compute(cases, answers, config.top_k)
    summary["config_name"] = config.name
    summary["description"] = config.description
    if config.retriever == "bm25":
        summary["bm25_threshold_sweep"] = metrics.threshold_sweep(cases, answers, [0, 2, 3, 4, 5, 6, 7, 8])

    directory = output / config.name
    directory.mkdir(parents=True, exist_ok=True)
    with open(directory / "answers.jsonl", "w", encoding="utf-8") as f:
        for a in answers:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    (directory / "metrics.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def _pct(x: float) -> str:
    return f"{100 * x:.1f} %"


def comparison_table(summaries: list[dict]) -> str:
    def hit_at_k(m: dict) -> float:
        return next(v for key, v in m["retrieval"].items() if key.startswith("hit@") and key != "hit@1")

    rows = [
        ("Hit@1 (page)", lambda m: _pct(m["retrieval"]["hit@1"])),
        ("Hit@k (page)", lambda m: _pct(hit_at_k(m))),
        ("MRR", lambda m: f"{m['retrieval']['mrr']:.3f}"),
        ("Coverage on answerable questions", lambda m: _pct(m["answerable_coverage"])),
        ("Abstention precision", lambda m: _pct(m["abstention"]["precision"])),
        ("Abstention recall", lambda m: _pct(m["abstention"]["recall"])),
        ("Abstention F1", lambda m: _pct(m["abstention"]["f1"])),
        ("Citation precision", lambda m: _pct(m["citations"]["citation_precision"])),
        ("Answers with a correct citation", lambda m: _pct(m["citations"]["answers_with_correct_citation"])),
        ("Faithfulness (judge)", lambda m: _pct(m["judge"]["faithfulness"]) if "judge" in m else "—"),
        ("Correctness (judge)", lambda m: _pct(m["judge"]["correctness"]) if "judge" in m else "—"),
        ("Total latency p50 (ms)", lambda m: f"{m['latency_ms']['total_p50']:.1f}"),
        ("Total latency p95 (ms)", lambda m: f"{m['latency_ms']['total_p95']:.1f}"),
    ]
    header = "| Metric | " + " | ".join(m["config_name"] for m in summaries) + " |"
    separator = "|---|" + "---|" * len(summaries)
    body = ["| " + label + " | " + " | ".join(f(m) for m in summaries) + " |" for label, f in rows]
    return "\n".join([header, separator, *body])


def evaluate(configs: list[Config], questions_path: str, output_dir: str = "results", use_judge: bool = False, limit: int | None = None) -> Path:
    cases = load_cases(questions_path)
    if limit:
        cases = cases[:limit]
    output = Path(output_dir) / datetime.now().strftime("%Y%m%d-%H%M%S")
    judge = None
    if use_judge:
        from .judge import Judge

        judge = Judge()
    summaries = [evaluate_config(c, cases, output, judge) for c in configs]
    counts = ", ".join(f"{t} {sum(c['type'] == t for c in cases)}" for t in ("answerable", "ambiguous", "unsupported"))
    report = [
        f"# Evaluation results — {output.name}",
        "",
        f"Question set: `{questions_path}` ({len(cases)} questions: {counts}).",
        "",
        comparison_table(summaries),
        "",
        "Metric definitions: see the methodology chapter of the thesis.",
    ]
    (output / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return output
