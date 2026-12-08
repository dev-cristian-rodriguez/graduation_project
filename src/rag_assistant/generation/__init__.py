"""Answer generators. They all receive the question and the retrieved chunks (numbered
F1..Fn) and return text that cites those chunks as [F1], [F2]..."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from ..models import SearchResult

NO_SUPPORT_MARKER = "NO_SUPPORT"


@dataclass
class Generation:
    text: str
    abstained: bool = False  # the generator declared there is no support (guard 2)
    reason: str | None = None
    details: dict | None = None  # e.g. tokens used, request id


class GenerationError(RuntimeError):
    """The generation service failed (network, credentials, rate limit...)."""


class Generator(Protocol):
    name: str

    def generate(self, question: str, results: list[SearchResult]) -> Generation: ...


def label_context(results: list[SearchResult]) -> str:
    blocks = []
    for i, r in enumerate(results, 1):
        blocks.append(f'<excerpt id="F{i}" source="{r.chunk.reference()}">\n{r.chunk.text}\n</excerpt>')
    return "\n\n".join(blocks)
