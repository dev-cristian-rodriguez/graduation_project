"""Command line: rag ingest | ask | evaluate | serve."""

from __future__ import annotations

import argparse
import json
import sys

from .config import Config
from .generation import GenerationError

DEFAULT_CONFIG = "configs/c1_bm25_claude.toml"


def cmd_ingest(args) -> int:
    from .pipeline import Assistant, load_or_chunk

    config = Config.from_toml(args.config)
    chunks = load_or_chunk(config, force=args.force)
    assistant = Assistant(config, None, None)
    assistant.chunks = chunks
    for d in assistant.documents():
        print(f"- {d['title']}: {d['pages']} pages, {d['chunks']} chunks")
    print(f"Total: {len(chunks)} chunks (size {config.chunk_size}, overlap {config.chunk_overlap}).")
    return 0


def cmd_ask(args) -> int:
    from .pipeline import Assistant

    assistant = Assistant.from_config(Config.from_toml(args.config))
    try:
        answer = assistant.answer(args.question)
    except GenerationError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(answer.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(answer.text)
    if answer.citations:
        print("\nSources:")
        for c in answer.citations:
            print(f"  [{c.label}] {c.reference}")
    for warning in answer.warnings:
        print(f"(warning) {warning}")
    suffix = f" — abstained: {answer.abstention_reason}" if answer.abstained else ""
    print(f"\n[{answer.config_name}] {answer.latencies_ms['total']:.1f} ms{suffix}")
    return 0


def cmd_evaluate(args) -> int:
    from .evaluation.runner import evaluate

    configs = [Config.from_toml(c) for c in (args.config or [DEFAULT_CONFIG])]
    output = evaluate(configs, args.questions, args.output, use_judge=args.judge, limit=args.limit)
    print((output / "report.md").read_text(encoding="utf-8"))
    print(f"Details in {output}/")
    return 0


def cmd_serve(args) -> int:
    import uvicorn

    from .api import create_app

    uvicorn.run(create_app(Config.from_toml(args.config)), host=args.host, port=args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag", description="RAG assistant for academic regulations")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ingest", help="Load and chunk the corpus documents")
    p.add_argument("--config", default=DEFAULT_CONFIG)
    p.add_argument("--force", action="store_true", help="Re-chunk even if the corpus did not change")
    p.set_defaults(func=cmd_ingest)

    p = sub.add_parser("ask", help="Ask a question")
    p.add_argument("question")
    p.add_argument("--config", default=DEFAULT_CONFIG)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("evaluate", help="Run the evaluation question set")
    p.add_argument("--config", action="append", help="Repeatable: one per configuration to compare")
    p.add_argument("--questions", default="data/evaluation/questions.jsonl")
    p.add_argument("--output", default="results")
    p.add_argument("--judge", action="store_true", help="Score faithfulness and correctness with an LLM judge")
    p.add_argument("--limit", type=int, help="Only the first N questions (quick checks)")
    p.set_defaults(func=cmd_evaluate)

    p = sub.add_parser("serve", help="Start the API and the web interface")
    p.add_argument("--config", default=DEFAULT_CONFIG)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.set_defaults(func=cmd_serve)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
