import sqlite3
from fastapi import HTTPException
from typing import Any

from app.models import TransactionIn


ACCOUNT_ID = 1


def get_account(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at FROM transactions WHERE account_id = ? ORDER BY id DESC",
        (ACCOUNT_ID,),
    ).fetchall()

    settled = {
        row["reference"] for row in rows if row["type"] == "card_settled"
    }

    balance = 0
    pending = 0
    transactions = []
    for row in rows:
        if row["type"] == "card_pending" and row["reference"] in settled:
            continue
        if row["type"] in ("transfer", "card_settled"):
            balance += row["amount_cents"]
        else:
            pending += row["amount_cents"]
        status = "pending" if row["type"] == "card_pending" else "booked"
        transactions.append({**dict(row), "status": status})
    return {
        "balance_cents": balance,
        "available_cents": balance + pending,
        "transactions": transactions,
    }


def euros(cents: int) -> str:
    return f"€{cents / 100:.2f}"


def record(conn: sqlite3.Connection, tx: TransactionIn) -> dict[str, Any]:

    existing = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at FROM transactions WHERE account_id = ? AND reference = ? AND type = ?",
        (ACCOUNT_ID, tx.reference, tx.type),
    ).fetchone()

    if tx.type == "card_settled":
        pending = conn.execute(
            "SELECT id FROM transactions WHERE account_id = ? AND reference = ? AND type = ?",
            (ACCOUNT_ID, tx.reference, "card_pending"),
        ).fetchone()
        if pending is None:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Settlement refused: no pending card payment with reference {tx.reference}."        
                )
            )

    if existing is not None:
        return {"transaction": dict(existing), "duplicate": True}
    available = get_account(conn)["available_cents"]

    if (
        tx.type != "card_settled"
        and tx.amount_cents < 0
        and available + tx.amount_cents < 0
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                f"Payment refused: you have {euros(available)} available, this payment needs {euros(-tx.amount_cents)}"
            ),
        )

    cursor = conn.execute(
        "INSERT INTO transactions (account_id, reference, type, amount_cents, label) VALUES(?, ?, ?, ?, ?)",
        (ACCOUNT_ID, tx.reference, tx.type, tx.amount_cents, tx.label),
    )
    row = conn.execute(
        "SELECT id, reference, type, amount_cents, label, received_at FROM transactions WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return {"transaction": dict(row), "duplicate": False}
