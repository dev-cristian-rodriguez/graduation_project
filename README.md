# RAG assistant for academic regulations

Prototype of the undergraduate thesis *«Desarrollo y evaluación de un asistente con Generación Aumentada
por Recuperación (RAG) y trazabilidad documental para consultar normativas y procedimientos
académicos»* (Software Engineering, Corporación Escuela Tecnológica del Oriente, Colombia).

The assistant answers **only** from the loaded documents, **cites** the page and article behind every
statement and **abstains** when it does not find enough support. The source documents and the
questions are in Spanish, so the answers are in Spanish; the code is in English.

```
question ─► Retriever (BM25 | dense | hybrid RRF) ─► Guard 1: score above threshold?
                                                          │ no → abstain
                                                          ▼ yes
                   Generator (Claude | extractive) ─► Guard 2: did it declare NO_SUPPORT?
                                                          ▼ no
                                 Guard 3: does it cite chunks that were actually retrieved?
                                                          ▼
                                 answer + citations ─► SQLite query log (audit)
```

## Layout

| Path | Contents |
|---|---|
| `src/rag_assistant/ingestion/` | Loads PDF, DOCX and TXT/MD files keeping the page of each text |
| `src/rag_assistant/chunking.py` | Overlapping chunks with metadata (document, page, chapter, article, paragraph) |
| `src/rag_assistant/retrieval/` | BM25, dense retriever (multilingual E5) and hybrid retriever (RRF) |
| `src/rag_assistant/generation/` | Claude generator, extractive baseline without an LLM, system prompt |
| `src/rag_assistant/guards.py` | Citation validation and abstention |
| `src/rag_assistant/pipeline.py` | Orchestration of the flow |
| `src/rag_assistant/query_log.py` | SQLite query log |
| `src/rag_assistant/messages.py` | User-facing messages (Spanish by default, English available) |
| `src/rag_assistant/api.py`, `web/` | FastAPI API and web interface |
| `src/rag_assistant/evaluation/` | Metrics, optional LLM judge and experiment runner |
| `configs/` | Experimental configurations C1–C4 |
| `data/corpus/` | Source documents (not versioned) |
| `data/evaluation/questions.jsonl` | 52 evaluation questions about the degree-options regulation |
| `docs/thesis/` | Thesis document (Spanish), Markdown chapters and the generated Word file |
| `tools/build_thesis.py` | Builds `docs/thesis/output/proyecto-de-grado.docx` from the chapters |
| `tests/` | Automated tests (pytest) |

## Installation

Requires Python 3.11 or newer.

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
# Optional, for the dense/hybrid configurations (C2, C4). CPU-only:
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -e '.[dense]'
```

Claude credentials (only for C1, C2 and the judge): `ant auth login`, or set `ANTHROPIC_API_KEY`.
C3 and C4 run offline at no cost.

## Usage

Copy the official documents to `data/corpus/` (PDF, DOCX, TXT or MD), then:

```bash
.venv/bin/rag ingest --config configs/c3_bm25_extractive.toml
.venv/bin/rag ask "¿Cuántas horas dura como mínimo la práctica empresarial?" --config configs/c1_bm25_claude.toml
.venv/bin/rag serve --config configs/c1_bm25_claude.toml     # http://127.0.0.1:8000
```

API: `POST /ask {"question": "..."}`, `GET /documents`, `GET /health`; interactive docs at `/docs`.

## Experiments

| Config | Retrieval | Chunk size / overlap | Generation |
|---|---|---|---|
| C1 | BM25 | 800 / 150 | Claude |
| C2 | Hybrid BM25 + E5 (RRF) | 500 / 100 | Claude |
| C3 | BM25 | 800 / 150 | Extractive (baseline) |
| C4 | Hybrid BM25 + E5 (RRF) | 500 / 100 | Extractive |

```bash
# No cost (retrieval and baseline):
.venv/bin/rag evaluate --config configs/c3_bm25_extractive.toml --config configs/c4_hybrid_extractive.toml
# With Claude and the faithfulness judge (uses the API: 52 questions × 2 configs + judge):
.venv/bin/rag evaluate --config configs/c1_bm25_claude.toml --config configs/c2_hybrid_claude.toml --judge
```

Each run creates `results/<timestamp>/` with `report.md` (comparison table) and, per configuration,
`answers.jsonl` and `metrics.json` (BM25 configurations also include a threshold sweep to calibrate
guard 1).

## Thesis document

```bash
.venv/bin/python tools/build_thesis.py   # requires LibreOffice (soffice)
```

## Tests

```bash
.venv/bin/python -m pytest
```

## Intellectual property and data

Under Article 26 of the institution's degree-options regulation, the intellectual property of degree
projects belongs to the Corporación Escuela Tecnológica del Oriente. Institutional documents in
`data/corpus/` are not versioned. The query log stores nothing that identifies the user (Colombian
Law 1581 of 2012).
