"""Splitting documents into chunks that keep their origin.

Every chunk carries its document and page and, when the text is a regulation, the chapter,
article and paragraph in force at that point, so it can be cited precisely. The heading
patterns match Spanish legal documents ("Capítulo", "Artículo", "Parágrafo").
"""

from __future__ import annotations

import re

from .models import Chunk, Document

# Upper-case Roman numerals only: avoids reading "capítulo cuarto" as "Capítulo C".
CHAPTER_RE = re.compile(r"[Cc]ap[ií]tulo\s+([IVXLC]+)\b")
ARTICLE_RE = re.compile(r"Art[ií]culo\s+(\d+)\s*[.:°º]", re.IGNORECASE)
PARAGRAPH_RE = re.compile(r"Par[aá]grafo\s+(\d+)\s*[.:]", re.IGNORECASE)
SENTENCE_BREAK_RE = re.compile(r"(?<=[.;:!?])\s+(?=[A-ZÁÉÍÓÚÑ\-–(¿¡\d])")
TABLE_OF_CONTENTS_RE = re.compile(r"\.{5,}")  # dot leaders of a table of contents


def _windows(text: str, size: int, overlap: int) -> list[tuple[int, int]]:
    """[start, end) windows of ~`size` characters that end at a sentence or word boundary
    when possible and overlap by ~`overlap` characters."""
    windows: list[tuple[int, int]] = []
    start, n = 0, len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:
            window = text[start:end]
            boundary = max((m.start() for m in SENTENCE_BREAK_RE.finditer(window)), default=-1)
            if boundary > size * 0.5:
                end = start + boundary
            else:
                space = window.rfind(" ")
                if space > size * 0.5:
                    end = start + space
        windows.append((start, end))
        if end >= n:
            break
        next_start = max(end - overlap, start + 1)
        # Do not start in the middle of a word.
        space = text.find(" ", next_start)
        start = space + 1 if 0 <= space < end else next_start
    return windows


def _heading_in_force(headings: list[tuple[int, str]], position: int, after: int = -1) -> str | None:
    """Last heading that starts before `position` and after `after`."""
    current = None
    for start, label in headings:
        if after < start < position:
            current = label
        elif start >= position:
            break
    return current


def _headings(pattern: re.Pattern, text: str, prefix: str) -> list[tuple[int, str]]:
    return [(m.start(), f"{prefix} {m.group(1).upper()}") for m in pattern.finditer(text)]


def chunk_document(document: Document, size: int = 800, overlap: int = 150) -> list[Chunk]:
    """Structure rule: each chunk takes the chapter, article and paragraph in force at its
    midpoint. If an article starts in the first half of the chunk, that article is cited;
    if it starts in the second half, the previous one is. Whatever is in force at the end of
    a page is inherited by the next page."""
    chunks: list[Chunk] = []
    chapter = article = paragraph = None  # state inherited from previous pages
    for page in document.pages:
        text = page.text
        if len(TABLE_OF_CONTENTS_RE.findall(text)) >= 3:
            # Table of contents: indexed, but its titles do not change the structure in force.
            for n, (start, end) in enumerate(_windows(text, size, overlap), 1):
                chunks.append(
                    Chunk(f"{document.id}#p{page.number}-{n}", document.id, document.title, page.number, text[start:end].strip())
                )
            continue
        chapters = _headings(CHAPTER_RE, text, "Capítulo")
        articles = _headings(ARTICLE_RE, text, "Artículo")
        paragraphs = _headings(PARAGRAPH_RE, text, "Parágrafo")

        def state_at(position: int) -> tuple[str | None, str | None, str | None]:
            chap = _heading_in_force(chapters, position) or chapter
            article_start = max((i for i, _ in articles if i < position), default=-1)
            if article_start >= 0:  # a new article starts on this page before `position`
                art = _heading_in_force(articles, position)
                par = _heading_in_force(paragraphs, position, after=article_start)
            else:
                art = article
                par = _heading_in_force(paragraphs, position) or paragraph
            return chap, art, par

        for n, (start, end) in enumerate(_windows(text, size, overlap), 1):
            chap, art, par = state_at(start + (end - start) // 2)
            chunks.append(
                Chunk(
                    id=f"{document.id}#p{page.number}-{n}",
                    document_id=document.id,
                    document_title=document.title,
                    page=page.number,
                    text=text[start:end].strip(),
                    article=art,
                    paragraph=par,
                    chapter=chap,
                )
            )
        chapter, article, paragraph = state_at(len(text) + 1)
    return chunks
