"""Loading of source documents (PDF, DOCX, TXT/MD) keeping the page each text came from."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from ..models import Document, Page

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def normalize_whitespace(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    # Join words hyphenated at a line break ("investi-\ngación").
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def document_id(path: Path) -> str:
    ascii_name = unicodedata.normalize("NFKD", path.stem).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-") or "document"


def readable_title(path: Path) -> str:
    return re.sub(r"[-_]+", " ", path.stem).strip().capitalize()


def load_pdf(path: Path) -> list[Page]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return [Page(i, normalize_whitespace(p.extract_text() or "")) for i, p in enumerate(reader.pages, 1)]


def load_docx(path: Path) -> list[Page]:
    """DOCX files have no fixed pages: a "logical page" is closed at every explicit page
    break or every ~3000 characters, so citations stay useful."""
    import docx

    pages: list[Page] = []
    current: list[str] = []
    length = 0

    def close_page() -> None:
        nonlocal current, length
        if current:
            pages.append(Page(len(pages) + 1, normalize_whitespace("\n".join(current))))
        current, length = [], 0

    for paragraph in docx.Document(str(path)).paragraphs:
        page_break = any(br.get(f"{_W}type") == "page" for br in paragraph._element.iter(f"{_W}br"))
        if paragraph.text.strip():
            current.append(paragraph.text)
            length += len(paragraph.text)
        if page_break or length >= 3000:
            close_page()
    close_page()
    return pages


def load_text(path: Path) -> list[Page]:
    text = path.read_text(encoding="utf-8")
    # A form feed (\f) separates pages in an exported TXT file.
    return [Page(i, normalize_whitespace(t)) for i, t in enumerate(text.split("\f"), 1)]


def load_document(path: str | Path) -> Document:
    path = Path(path)
    extension = path.suffix.lower()
    if extension == ".pdf":
        pages = load_pdf(path)
    elif extension == ".docx":
        pages = load_docx(path)
    elif extension in {".txt", ".md"}:
        pages = load_text(path)
    else:
        raise ValueError(f"unsupported format: {path.name}")
    pages = [p for p in pages if p.text]
    return Document(document_id(path), readable_title(path), str(path), tuple(pages))


def load_directory(directory: str | Path) -> list[Document]:
    directory = Path(directory)
    paths = sorted(
        p for p in directory.rglob("*") if p.suffix.lower() in SUPPORTED_EXTENSIONS and not p.name.startswith(".")
    )
    return [load_document(p) for p in paths]
