import sqlite3
from typing import Any

ACCOUNT_ID = 1


def get_account(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at"
        " FROM transactions WHERE account_id = ? ORDER BY id",
        (ACCOUNT_ID,),
    ).fetchall()

    return {
        "balance_cents": 0,
        "available_cents": 0,
        "transactions": [dict(row) for row in rows],
    }
