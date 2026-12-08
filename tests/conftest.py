import pytest

from rag_assistant.chunking import chunk_document
from rag_assistant.config import Config
from rag_assistant.models import Document, Page

# Sample text in Spanish, like the real corpus.
PAGES = [
    "Capítulo I: Denominación Artículo 1. La opción de grado es un requisito parcial para obtener el título. "
    "Artículo 2. La opción de grado incentiva la investigación aplicada.",
    "Capítulo III: Modalidades Artículo 7. Proyecto de grado. Parágrafo 5. El informe final vale el sesenta por "
    "ciento (60%) y la sustentación el cuarenta por ciento (40%). La nota mínima aprobatoria es tres cinco (3.5).",
    "Parágrafo 15. El número de estudiantes para el proyecto de grado es máximo dos (2) integrantes. "
    "Artículo 9. La práctica empresarial no podrá ser inferior a 700 horas.",
]


@pytest.fixture
def document() -> Document:
    return Document("regulation", "Regulation", "regulation.txt", tuple(Page(i, t) for i, t in enumerate(PAGES, 1)))


@pytest.fixture
def chunks(document):
    return chunk_document(document, size=120, overlap=20)


@pytest.fixture
def config(tmp_path) -> Config:
    return Config(
        name="test", generator="extractive", top_k=3, bm25_threshold=1.0, chunk_size=120, chunk_overlap=20,
        corpus_dir=str(tmp_path / "corpus"), index_dir=str(tmp_path / "indexes"), query_log=":memory:",
    )
