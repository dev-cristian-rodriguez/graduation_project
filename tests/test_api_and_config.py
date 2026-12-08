from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from rag_assistant.api import create_app
from rag_assistant.config import Config
from rag_assistant.generation.extractive import ExtractiveGenerator
from rag_assistant.pipeline import Assistant
from rag_assistant.retrieval.bm25 import BM25Retriever


@pytest.fixture
def client(config, chunks):
    assistant = Assistant(config, BM25Retriever(threshold=1.0), ExtractiveGenerator())
    assistant.load(chunks)
    return TestClient(create_app(config, assistant))


def test_health_and_documents(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/documents").json()[0]["pages"] == 3
    assert "assistant" in client.get("/").text


def test_ask(client):
    d = client.post("/ask", json={"question": "¿Cuántas horas dura la práctica empresarial?"}).json()
    assert not d["abstained"] and d["citations"] and "700" in d["text"]


def test_ask_validates_input(client):
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_repository_configs_are_valid():
    for path in Path("configs").glob("*.toml"):
        config = Config.from_toml(path)
        assert config.name and not config.extra, f"{path}: unknown keys {config.extra}"


def test_invalid_config():
    with pytest.raises(ValueError):
        Config(chunk_overlap=900, chunk_size=800).validate()
