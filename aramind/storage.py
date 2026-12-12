"""Histórico privado em SQLite no perfil local do usuário."""
from __future__ import annotations

import sqlite3
from pathlib import Path

DEFAULT_DB = Path.home() / ".aramind" / "history.sqlite3"


def _connect(path: Path = DEFAULT_DB) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(path: Path = DEFAULT_DB) -> None:
    with _connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            source TEXT NOT NULL,
            output TEXT NOT NULL,
            model TEXT NOT NULL
        )""")


def save_entry(kind: str, title: str, source: str, output: str, model: str, path: Path = DEFAULT_DB) -> None:
    with _connect(path) as db:
        db.execute("INSERT INTO history(kind,title,source,output,model) VALUES(?,?,?,?,?)", (kind, title[:140], source, output, model))


def list_entries(search: str = "", limit: int = 100, path: Path = DEFAULT_DB) -> list[dict[str, str]]:
    initialize(path)
    with _connect(path) as db:
        if search.strip():
            term = f"%{search.strip()}%"
            rows = db.execute("SELECT * FROM history WHERE title LIKE ? OR source LIKE ? OR output LIKE ? ORDER BY id DESC LIMIT ?", (term, term, term, limit)).fetchall()
        else:
            rows = db.execute("SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]


def clear_history(path: Path = DEFAULT_DB) -> None:
    with _connect(path) as db:
        db.execute("DELETE FROM history")