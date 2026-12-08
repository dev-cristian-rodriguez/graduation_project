"""Build the thesis document (written in Spanish) from its Markdown chapters.

Usage (from the repository root):
    .venv/bin/python -I tools/build_thesis.py

Output:
    docs/thesis/output/proyecto-de-grado.html
    docs/thesis/output/proyecto-de-grado.docx   (requires LibreOffice: soffice)
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS_DIR = ROOT / "docs" / "thesis"
OUTPUT_DIR = CHAPTERS_DIR / "output"
OUTPUT_NAME = "proyecto-de-grado"

CSS = """
@page { size: Letter; margin: 2.54cm 2.54cm 2.54cm 3cm; }
body { font-family: 'Times New Roman', Times, serif; font-size: 12pt; line-height: 1.5;
       text-align: justify; }
h1 { font-size: 14pt; text-align: center; text-transform: uppercase; margin-top: 0; }
h2 { font-size: 12pt; }
h3, h4 { font-size: 12pt; font-style: italic; }
p { margin: 0 0 10pt 0; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; line-height: 1.15;
        margin-bottom: 12pt; }
th, td { border: 1px solid #000; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #e6e6e6; }
pre, code { font-family: 'DejaVu Sans Mono', 'Courier New', monospace; font-size: 8pt;
            line-height: 1.1; }
pre { white-space: pre; border: 1px solid #999; padding: 6pt; }
blockquote { margin: 6pt 24pt; font-style: italic; }
.portada { text-align: center; }
.salto { page-break-before: always; }
.toc ul { list-style: none; }
"""

PAGE_BREAK = '\n\n<div class="salto"></div>\n\n'


def chapter_files() -> list[Path]:
    files = sorted(CHAPTERS_DIR.glob("[0-9][0-9]-*.md"))
    if not files:
        sys.exit(f"No chapters found in {CHAPTERS_DIR}")
    return files


def join_chapters(files: list[Path]) -> str:
    parts: list[str] = []
    for path in files:
        parts.append(path.read_text(encoding="utf-8"))
        # The table of contents goes right after the abstract.
        if path.name.startswith("01-"):
            parts.append("# Tabla de contenido\n\n[TOC]")
    return PAGE_BREAK.join(parts)


def to_html(markdown_text: str) -> str:
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "md_in_html", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "1-3", "title": ""}},
    )
    body = md.convert(markdown_text)
    # The table of contents must not list itself.
    body = re.sub(r'<li><a href="#tabla-de-contenido">.*?</a></li>', "", body)
    # LibreOffice ignores a page break on an empty <div>: move it to the next element.
    body = re.sub(
        r'<div class="salto"></div>\s*<(h1|h2|p|div)(\s|>)',
        r'<\1 style="page-break-before: always"\2',
        body,
    )
    return (
        "<!DOCTYPE html>\n<html lang=\"es\">\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>Proyecto de grado — Asistente RAG</title>\n<style>{CSS}</style>\n"
        f"</head>\n<body>\n{body}\n</body>\n</html>\n"
    )


def to_docx(html_path: Path) -> Path | None:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("Warning: LibreOffice (soffice) not found; only the HTML was generated.")
        return None
    # Use a throwaway profile so it does not clash with an already open LibreOffice.
    with tempfile.TemporaryDirectory(prefix="lo-profile-") as profile:
        subprocess.run(
            [
                soffice,
                f"-env:UserInstallation=file://{profile}",
                "--headless",
                "--infilter=HTML (StarWriter)",
                "--convert-to",
                "docx:MS Word 2007 XML",
                "--outdir",
                str(OUTPUT_DIR),
                str(html_path),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=300,
        )
    docx_path = OUTPUT_DIR / f"{OUTPUT_NAME}.docx"
    return docx_path if docx_path.exists() else None


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    files = chapter_files()
    html_path = OUTPUT_DIR / f"{OUTPUT_NAME}.html"
    html_path.write_text(to_html(join_chapters(files)), encoding="utf-8")
    print(f"HTML: {html_path.relative_to(ROOT)} ({len(files)} chapters)")
    docx_path = to_docx(html_path)
    if docx_path:
        print(f"DOCX: {docx_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
