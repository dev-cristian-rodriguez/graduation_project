"""HTTP API (FastAPI) and a minimal web interface."""

from __future__ import annotations

from importlib.resources import files

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .config import Config
from .generation import GenerationError
from .pipeline import Assistant


class Query(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


def create_app(config: Config, assistant: Assistant | None = None) -> FastAPI:
    app = FastAPI(title="RAG assistant for academic regulations", version="0.1.0")
    app.state.assistant = assistant or Assistant.from_config(config)

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home() -> str:
        return files("rag_assistant").joinpath("web/index.html").read_text(encoding="utf-8")

    @app.get("/health")
    def health() -> dict:
        a: Assistant = app.state.assistant
        return {"status": "ok", "config": a.config.name, "chunks": len(a.chunks)}

    @app.get("/documents")
    def documents() -> list[dict]:
        return app.state.assistant.documents()

    # Synchronous handler: FastAPI runs it in a worker thread, so it does not block the server.
    @app.post("/ask")
    def ask(query: Query) -> dict:
        try:
            return app.state.assistant.answer(query.question).to_dict()
        except GenerationError as e:
            raise HTTPException(status_code=502, detail=str(e)) from e
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e)) from e

    return app
