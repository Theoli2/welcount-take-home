import sqlite3
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI

from app import db, ledger
from app.models import TransactionIn

@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    db.init_db()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/account")
def get_account(
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    return ledger.get_account(conn)


@app.post("/api/transactions", status_code=201) 
def post_transaction(
    tx: TransactionIn,
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    return ledger.record(conn, tx)
