from rag_assistant.chunking import _windows, chunk_document
from rag_assistant.models import Document, Page


def test_windows_cover_the_whole_text_with_overlap():
    text = " ".join(f"word{i}." for i in range(200))
    windows = _windows(text, 100, 20)
    assert windows[0][0] == 0 and windows[-1][1] == len(text)
    for (_, end_a), (start_b, _) in zip(windows, windows[1:]):
        assert start_b < end_a  # they overlap
    assert all(end - start <= 100 for start, end in windows)


def test_chunks_keep_their_origin(chunks):
    assert all(c.document_id == "regulation" for c in chunks)
    assert {c.page for c in chunks} == {1, 2, 3}
    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids))


def test_detects_article_and_paragraph(chunks):
    chunk = next(c for c in chunks if "60%" in c.text)
    assert chunk.article == "Artículo 7"
    assert chunk.paragraph == "Parágrafo 5"
    assert chunk.chapter == "Capítulo III"


def test_article_is_inherited_across_pages(chunks):
    chunk = next(c for c in chunks if "integrantes" in c.text)
    assert chunk.page == 3
    assert chunk.article == "Artículo 7"
    assert chunk.paragraph == "Parágrafo 15"


def test_new_article_resets_paragraph():
    doc = Document("d", "D", "d.txt", (Page(1, "Artículo 1. Texto. Parágrafo 3. Algo más. Artículo 2. Otro texto distinto y largo."),))
    last = chunk_document(doc, size=40, overlap=5)[-1]
    assert last.article == "Artículo 2"
    assert last.paragraph is None


def test_readable_reference(chunks):
    chunk = next(c for c in chunks if "60%" in c.text)
    assert chunk.reference() == "Regulation — p. 2 — Artículo 7, Parágrafo 5"


def test_table_of_contents_does_not_set_chapter():
    toc = "Contenido Capítulo I: Denominación ........ 5 Capítulo II: Comité ........ 6 Capítulo VII: Autor ........ 31"
    doc = Document("d", "D", "d.txt", (Page(1, toc), Page(2, "Presentación: en el capítulo cuarto se habla de pagos.")))
    intro = chunk_document(doc, 800, 100)[-1]
    assert intro.page == 2 and intro.chapter is None
