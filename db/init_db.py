"""Build the SQLite database from schema.sql and seed.sql."""

import os
import sqlite3
import sys
from pathlib import Path

DB_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = DB_DIR / "schema.sql"
SEED_FILE = DB_DIR / "seed.sql"


def init_db(db_path: str) -> bool:
    """Create and seed the database. Returns False if it already existed."""
    path = Path(db_path)
    # Never wipe existing data on container restart
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        conn.executescript(SEED_FILE.read_text(encoding="utf-8"))
        conn.commit()
    except Exception:
        conn.close()
        # Remove half-built file so the next run retries cleanly
        path.unlink(missing_ok=True)
        raise
    conn.close()
    return True


def main() -> int:
    db_path = os.environ.get("DATABASE_PATH")
    if not db_path:
        print("DATABASE_PATH is not set", file=sys.stderr)
        return 1
    if init_db(db_path):
        print(f"Created and seeded database at {db_path}")
    else:
        print(f"Database already exists at {db_path}, leaving it unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
