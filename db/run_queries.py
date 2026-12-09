"""Run every query in queries.sql and print the results."""

import os
import sqlite3
import sys
from pathlib import Path

QUERIES_FILE = Path(__file__).resolve().parent / "queries.sql"


def split_queries(sql: str) -> list[tuple[str, str]]:
    """Return (title, statement) pairs, using each leading comment as title."""
    results = []
    for chunk in sql.split(";"):
        lines = [line for line in chunk.strip().splitlines() if line.strip()]
        if not lines:
            continue
        comments = [l.strip()[2:].strip() for l in lines if l.strip().startswith("--")]
        title = comments[0] if comments else "Query"
        results.append((title, "\n".join(lines)))
    return results


def print_table(cursor: sqlite3.Cursor) -> None:
    headers = [col[0] for col in cursor.description]
    rows = [[("" if v is None else str(v)) for v in row] for row in cursor.fetchall()]
    widths = [max(len(h), *(len(r[i]) for r in rows)) if rows else len(h)
              for i, h in enumerate(headers)]
    print("  ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for row in rows:
        print("  ".join(v.ljust(w) for v, w in zip(row, widths)))
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")


def main() -> int:
    db_path = os.environ.get("DATABASE_PATH")
    if not db_path or not Path(db_path).exists():
        print("DATABASE_PATH is not set or the file does not exist", file=sys.stderr)
        return 1
    # Read-only mode, so the demo cannot change data
    conn = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    try:
        for title, statement in split_queries(QUERIES_FILE.read_text(encoding="utf-8")):
            print(f"\n== {title} ==")
            print_table(conn.execute(statement))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
