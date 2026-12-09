import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

DB_DIR = Path(__file__).resolve().parents[2] / "db"


@pytest.fixture
def db_path(tmp_path, monkeypatch) -> Path:
    """Fresh seeded SQLite file for every test."""
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    conn.executescript((DB_DIR / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((DB_DIR / "seed.sql").read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    monkeypatch.setenv("DATABASE_PATH", str(path))
    return path


@pytest.fixture
def client(db_path) -> TestClient:
    # App is built after DATABASE_PATH points at the temp file
    with TestClient(create_app()) as test_client:
        yield test_client
