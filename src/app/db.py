import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from .config import DB_PATH


def utc_now():
    return datetime.now(timezone.utc).isoformat()


SCHEMA = """
CREATE TABLE IF NOT EXISTS manuscripts (
    manuscript_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    collection TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'REGISTERED',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS condition_assessments (
    assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    manuscript_id TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT NOT NULL,
    assessed_by TEXT NOT NULL,
    assessed_at TEXT NOT NULL,
    FOREIGN KEY(manuscript_id) REFERENCES manuscripts(manuscript_id)
);

CREATE TABLE IF NOT EXISTS treatment_plans (
    plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
    manuscript_id TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    approved INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    approved_at TEXT,
    FOREIGN KEY(manuscript_id) REFERENCES manuscripts(manuscript_id)
);

CREATE TABLE IF NOT EXISTS treatment_steps (
    step_id INTEGER PRIMARY KEY AUTOINCREMENT,
    manuscript_id TEXT NOT NULL,
    step_order INTEGER NOT NULL,
    step_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',
    completed_at TEXT,
    UNIQUE(manuscript_id, step_order),
    FOREIGN KEY(manuscript_id) REFERENCES manuscripts(manuscript_id)
);

CREATE TABLE IF NOT EXISTS conversation_sessions (
    session_id TEXT PRIMARY KEY,
    current_manuscript_id TEXT,
    state_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL
);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.executescript(SCHEMA)
        conn.commit()


@contextmanager
def db():
    conn = connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
