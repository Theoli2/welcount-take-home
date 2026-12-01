import sqlite3
from typing import Any

from app.models import TransactionIn


ACCOUNT_ID = 1


def get_account(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at FROM transactions WHERE account_id = ? ORDER BY id",
        (ACCOUNT_ID,),
    ).fetchall()

    balance = 0
    for row in rows:
        if row["type"] == "transfer":
            balance += row["amount_cents"]

    return {
        "balance_cents": balance,
        "available_cents": balance,
        "transactions": [dict(row) for row in rows],
    }


def record(conn: sqlite3.Connection, tx: TransactionIn) -> dict[str, Any]:
    cursor = conn.execute(
        "INSERT INTO transactions (account_id, reference, type, amount_cents, label) VALUES(?, ?, ?, ?, ?)",
        (ACCOUNT_ID, tx.reference, tx.type, tx.amount_cents, tx.label),
    )
    row = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at FROM transactions WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return {"transaction": dict(row), "duplicate": False}
