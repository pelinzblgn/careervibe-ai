from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src.core.config import settings


SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cv_name TEXT NOT NULL,
    job_title TEXT NOT NULL,
    company TEXT NOT NULL DEFAULT '',
    overall_score REAL NOT NULL,
    semantic_score REAL NOT NULL,
    skill_score REAL NOT NULL,
    keyword_score REAL NOT NULL,
    matched_skills_json TEXT NOT NULL,
    missing_skills_json TEXT NOT NULL,
    recommendations_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_analyses_created_at
ON analyses(created_at DESC);
"""


def init_database() -> None:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(settings.database_path) as conn:
        conn.executescript(SCHEMA)
        conn.commit()


@contextmanager
def get_connection():
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
