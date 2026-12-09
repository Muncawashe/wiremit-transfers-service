"""SQLite connection helpers: one connection per request."""

import sqlite3
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import quote

from fastapi import Request


def connect(database_path: str) -> sqlite3.Connection:
    """Open an existing database file with foreign keys enforced."""
    # mode=rw fails if the file is missing, never creates it
    uri = f"file:{quote(Path(database_path).as_posix(), safe='/:')}?mode=rw"
    # FastAPI may run setup and endpoint on different threads
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    """FastAPI dependency that yields a connection and always closes it."""
    conn = connect(request.app.state.settings.database_path)
    try:
        yield conn
    finally:
        conn.close()
