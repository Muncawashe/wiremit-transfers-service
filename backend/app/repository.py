"""All SQL for the service. Parameterised queries only."""

import sqlite3
from uuid import uuid4

from app.money import from_cents


def row_to_transfer(row: sqlite3.Row) -> dict:
    """Database row to API response shape."""
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": from_cents(row["amount_cents"]),
        "fee": from_cents(row["fee_cents"]),
        "total": from_cents(row["total_cents"]),
        "status": row["status"],
        # Stored as UTC "YYYY-MM-DD HH:MM:SS"; return ISO 8601
        "createdAt": row["created_at"].replace(" ", "T") + "Z",
    }


def customer_exists(conn: sqlite3.Connection, customer_id: str) -> bool:
    row = conn.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return row is not None


def get_recipient_owner(conn: sqlite3.Connection, recipient_id: str) -> str | None:
    """Return the recipient's customer id, or None if missing."""
    row = conn.execute(
        "SELECT customer_id FROM recipients WHERE id = ?", (recipient_id,)
    ).fetchone()
    return row["customer_id"] if row else None


def insert_transfer(
    conn: sqlite3.Connection,
    customer_id: str,
    recipient_id: str,
    amount_cents: int,
    fee_cents: int,
    total_cents: int,
) -> dict:
    row = conn.execute(
        """
        INSERT INTO transfers
            (id, customer_id, recipient_id, amount_cents, fee_cents, total_cents, status)
        VALUES (?, ?, ?, ?, ?, ?, 'PENDING')
        RETURNING *
        """,
        (str(uuid4()), customer_id, recipient_id, amount_cents, fee_cents, total_cents),
    ).fetchone()
    conn.commit()
    return row_to_transfer(row)


def get_transfer(conn: sqlite3.Connection, transfer_id: str) -> dict | None:
    row = conn.execute("SELECT * FROM transfers WHERE id = ?", (transfer_id,)).fetchone()
    return row_to_transfer(row) if row else None


def cancel_pending_transfer(conn: sqlite3.Connection, transfer_id: str) -> dict | None:
    """Cancel in one statement, so two requests cannot both succeed."""
    row = conn.execute(
        """
        UPDATE transfers SET status = 'CANCELLED'
        WHERE id = ? AND status = 'PENDING'
        RETURNING *
        """,
        (transfer_id,),
    ).fetchone()
    conn.commit()
    return row_to_transfer(row) if row else None


def list_customer_transfers(
    conn: sqlite3.Connection, customer_id: str, status: str | None = None
) -> list[dict]:
    """Newest first; rowid breaks ties within the same second."""
    rows = conn.execute(
        """
        SELECT * FROM transfers
        WHERE customer_id = ?
          AND (? IS NULL OR status = ?)
        ORDER BY created_at DESC, rowid DESC
        """,
        (customer_id, status, status),
    ).fetchall()
    return [row_to_transfer(row) for row in rows]
