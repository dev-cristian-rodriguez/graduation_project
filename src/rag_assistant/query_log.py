"""Query log in SQLite, for auditing and analysis.

Nothing that identifies the user is stored (Colombian Law 1581 of 2012). The question is free
text, though: the web interface asks users not to type personal data in it.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from .models import Answer

SCHEMA = """
CREATE TABLE IF NOT EXISTS queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,         -- ISO 8601, UTC
    config_name TEXT NOT NULL,        -- name of the experimental configuration
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    abstained INTEGER NOT NULL,       -- 1 if the system did not answer for lack of support
    abstention_reason TEXT,
    citations TEXT NOT NULL,          -- JSON: [{label, chunk_id, reference}]
    retrieved TEXT NOT NULL,          -- JSON: [{rank, score, chunk_id}]
    latencies_ms TEXT NOT NULL,       -- JSON: {retrieval, generation, total}
    warnings TEXT NOT NULL            -- JSON: [text]
);
CREATE INDEX IF NOT EXISTS idx_queries_created_at ON queries(created_at);
"""


class QueryLog:
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._connection.executescript(SCHEMA)

    def save(self, answer: Answer) -> int:
        d = answer.to_dict()
        with self._lock:
            cursor = self._connection.execute(
                "INSERT INTO queries (created_at, config_name, question, answer, abstained, abstention_reason,"
                " citations, retrieved, latencies_ms, warnings) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    answer.config_name,
                    answer.question,
                    answer.text,
                    int(answer.abstained),
                    answer.abstention_reason,
                    json.dumps([{k: c[k] for k in ("label", "chunk_id", "reference")} for c in d["citations"]], ensure_ascii=False),
                    json.dumps([{k: r[k] for k in ("rank", "score", "chunk_id")} for r in d["retrieved"]], ensure_ascii=False),
                    json.dumps(d["latencies_ms"]),
                    json.dumps(answer.warnings, ensure_ascii=False),
                ),
            )
            self._connection.commit()
            return int(cursor.lastrowid)

    def latest(self, n: int = 20) -> list[dict]:
        with self._lock:
            cursor = self._connection.execute("SELECT * FROM queries ORDER BY id DESC LIMIT ?", (n,))
            columns = [c[0] for c in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def close(self) -> None:
        with self._lock:
            self._connection.close()
