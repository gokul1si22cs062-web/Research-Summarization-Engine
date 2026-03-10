"""
database.py — Local SQLite database management
Handles: runs, logs, state transitions, documents, extracted keywords
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path("data/agent.db")


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables if they don't exist."""
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id      TEXT PRIMARY KEY,
            goal        TEXT NOT NULL,
            seed        INTEGER NOT NULL,
            scenario    TEXT DEFAULT 'normal',
            state       TEXT DEFAULT 'IDLE',
            steps       INTEGER DEFAULT 0,
            tool_calls  INTEGER DEFAULT 0,
            created_at  TEXT NOT NULL,
            finished_at TEXT
        );

        CREATE TABLE IF NOT EXISTS logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id      TEXT NOT NULL,
            ts          TEXT NOT NULL,
            role        TEXT NOT NULL,
            content     TEXT NOT NULL,
            tool_name   TEXT,
            tool_input  TEXT,
            tool_output TEXT,
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        );

        CREATE TABLE IF NOT EXISTS state_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id      TEXT NOT NULL,
            from_state  TEXT NOT NULL,
            to_state    TEXT NOT NULL,
            ts          TEXT NOT NULL,
            FOREIGN KEY (run_id) REFERENCES runs(run_id)
        );

        CREATE TABLE IF NOT EXISTS documents (
            doc_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            content     TEXT NOT NULL,
            created_at  TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS keywords (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id      TEXT NOT NULL,
            doc_id      INTEGER,
            query       TEXT,
            keywords    TEXT NOT NULL,
            created_at  TEXT NOT NULL,
            FOREIGN KEY (run_id) REFERENCES runs(run_id),
            FOREIGN KEY (doc_id) REFERENCES documents(doc_id)
        );

        CREATE TABLE IF NOT EXISTS summaries (
            summary_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            document_title TEXT NOT NULL,
            file_type   TEXT NOT NULL,
            original_content TEXT NOT NULL,
            summary     TEXT NOT NULL,
            word_count  INTEGER,
            summary_length INTEGER,
            created_at  TEXT NOT NULL
        );
        """)


# ── Run CRUD ──────────────────────────────────────────────────────────────────

def create_run(run_id: str, goal: str, seed: int, scenario: str = "normal"):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO runs (run_id, goal, seed, scenario, state, created_at) VALUES (?,?,?,?,?,?)",
            (run_id, goal, seed, scenario, "IDLE", datetime.now().isoformat()),
        )


def update_run(run_id: str, **kwargs):
    if not kwargs:
        return
    fields = ", ".join(f"{k}=?" for k in kwargs)
    vals = list(kwargs.values()) + [run_id]
    with get_conn() as conn:
        conn.execute(f"UPDATE runs SET {fields} WHERE run_id=?", vals)


def get_run(run_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
        return dict(row) if row else None


def get_all_runs() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM runs ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


# ── Log CRUD ──────────────────────────────────────────────────────────────────

def add_log(run_id: str, role: str, content: str,
            tool_name: str = None, tool_input: dict = None, tool_output: str = None):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO logs (run_id, ts, role, content, tool_name, tool_input, tool_output) VALUES (?,?,?,?,?,?,?)",
            (run_id, datetime.now().strftime("%H:%M:%S"), role, content,
             tool_name,
             json.dumps(tool_input) if tool_input else None,
             tool_output),
        )


def get_logs(run_id: str) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM logs WHERE run_id=? ORDER BY id", (run_id,)).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["tool_input"] = json.loads(d["tool_input"]) if d["tool_input"] else None
            result.append(d)
        return result


# ── State History CRUD ────────────────────────────────────────────────────────

def add_state_transition(run_id: str, from_state: str, to_state: str):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO state_history (run_id, from_state, to_state, ts) VALUES (?,?,?,?)",
            (run_id, from_state, to_state, datetime.now().strftime("%H:%M:%S")),
        )


def get_state_history(run_id: str) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM state_history WHERE run_id=? ORDER BY id", (run_id,)
        ).fetchall()
        return [dict(r) for r in rows]


# ── Document Store CRUD ───────────────────────────────────────────────────────

def add_document(title: str, content: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO documents (title, content, created_at) VALUES (?,?,?)",
            (title, content, datetime.now().isoformat()),
        )
        return cur.lastrowid


def get_document(doc_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone()
        return dict(row) if row else None


def search_documents(query: str) -> list[dict]:
    """Simple keyword-based full-text search."""
    terms = query.lower().split()
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM documents").fetchall()
        results = []
        for row in rows:
            text = (row["title"] + " " + row["content"]).lower()
            if any(t in text for t in terms):
                results.append(dict(row))
        return results


def get_all_documents() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM documents ORDER BY doc_id DESC").fetchall()
        return [dict(r) for r in rows]


def delete_document(doc_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM documents WHERE doc_id=?", (doc_id,))


# ── Keywords CRUD ─────────────────────────────────────────────────────────────

def save_keywords(run_id: str, keywords: list[str], query: str = None, doc_id: int = None):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO keywords (run_id, doc_id, query, keywords, created_at) VALUES (?,?,?,?,?)",
            (run_id, doc_id, query, json.dumps(keywords), datetime.now().isoformat()),
        )


def get_keywords_for_run(run_id: str) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM keywords WHERE run_id=? ORDER BY id", (run_id,)
        ).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["keywords"] = json.loads(d["keywords"])
            result.append(d)
        return result


# ── Summary CRUD ──────────────────────────────────────────────────────────────

def add_summary(document_title: str, file_type: str, original_content: str,
                summary: str, word_count: int, summary_length: int) -> int:
    """Save a document summary to the database."""
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO summaries 
               (document_title, file_type, original_content, summary, word_count, summary_length, created_at) 
               VALUES (?,?,?,?,?,?,?)""",
            (document_title, file_type, original_content, summary, word_count, summary_length, datetime.now().isoformat()),
        )
        return cur.lastrowid


def get_summary(summary_id: int) -> dict | None:
    """Retrieve a summary by ID."""
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM summaries WHERE summary_id=?", (summary_id,)).fetchone()
        return dict(row) if row else None


def get_all_summaries() -> list[dict]:
    """Retrieve all summaries ordered by most recent first."""
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM summaries ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def search_summaries(query: str) -> list[dict]:
    """Search summaries by document title."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM summaries WHERE document_title LIKE ? ORDER BY created_at DESC",
            (f"%{query}%",)
        ).fetchall()
        return [dict(r) for r in rows]


def delete_summary(summary_id: int):
    """Delete a summary by ID."""
    with get_conn() as conn:
        conn.execute("DELETE FROM summaries WHERE summary_id=?", (summary_id,))
