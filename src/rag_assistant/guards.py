"""Guards against unsupported answers.

Guard 1 (retrieval): if the best chunk does not pass the threshold, the generator is not called.
Guard 2 (generation): the generator declares NO_SUPPORT.
Guard 3 (verification): every [Fn] citation must point to a retrieved chunk; an answer without
any valid citation is treated as unsupported.
"""

from __future__ import annotations

import re

from .models import Citation, SearchResult

CITATION_RE = re.compile(r"\[\s*F\s*(\d+)\s*(?:[,;]\s*F?\s*(\d+)\s*)*\]")
NUMBER_RE = re.compile(r"F?\s*(\d+)")


def cited_numbers(text: str) -> list[int]:
    """Cited chunk numbers, in order of appearance and without repeats.
    Accepts [F1], [F1][F2], [F1, F3] and [F1; F2]."""
    seen: list[int] = []
    for match in CITATION_RE.finditer(text):
        for n in NUMBER_RE.findall(match.group(0)):
            if int(n) not in seen:
                seen.append(int(n))
    return seen


def validate_citations(text: str, results: list[SearchResult]) -> tuple[list[Citation], list[int]]:
    """Returns (valid citations, invalid numbers)."""
    valid, invalid = [], []
    for n in cited_numbers(text):
        if 1 <= n <= len(results):
            chunk = results[n - 1].chunk
            valid.append(Citation(f"F{n}", chunk.id, chunk.reference(), chunk.text))
        else:
            invalid.append(n)
    return valid, invalid


def strip_invalid_citations(text: str, invalid: list[int]) -> str:
    for n in invalid:
        text = re.sub(rf"\[\s*F\s*{n}\s*\]", "", text)
    return re.sub(r"\s{2,}", " ", text).strip()
