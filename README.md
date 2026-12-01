# Welcount Take-Home

A small payment account for Welcount: a FastAPI and SQLite API that records transactions (transfers and card payments) and returns the balance, the available balance and the list of transactions. The money rules are covered by tests written before the code.

## Requirements

- Python 3.11 or newer
- git

SQLite is built into Python, so there is nothing else to install.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs. The database file `welcount.db` is created on first start, with one empty account.

## Test

In a second terminal, with the virtual environment activated:

```bash
pytest
```

Each test runs against its own temporary database, so the tests never touch `welcount.db` and can run in any order.

## Try it

On http://127.0.0.1:8000/docs, open `POST /api/transactions`, click "Try it out", and send these one after the other. After each one, call `GET /api/account` to see the figures.

| Step | Body | Result |
| --- | --- | --- |
| 1 | `{"amount_cents": 10000, "label": "Salary", "reference": "t1", "type": "transfer"}` | 201. Balance €100, available €100 |
| 2 | `{"amount_cents": -3000, "label": "Bakery", "reference": "A", "type": "card_pending"}` | 201. Balance €100, available €70; the payment shows as `pending` |
| 3 | `{"amount_cents": -3500, "label": "Bakery", "reference": "A", "type": "card_settled"}` | 201. Both figures €65; the bakery payment shows once, as `booked` |
| 4 | `{"amount_cents": -50000, "label": "Rent", "reference": "t2", "type": "transfer"}` | 409, with the reason in `detail` |
| 5 | Step 3 again | 200 with `"duplicate": true`; the figures do not change |

Amounts are signed whole cents: money in is positive, money out is negative.

## API

- `POST /api/transactions`:
  - 201 when the transaction is new;
  - 200 with `"duplicate": true` when the same reference and type was already received;
  - 409 when a rule refuses it;
  - 422 when the input is badly formed.
- `GET /api/account`: `balance_cents`, `available_cents`, and `transactions`, newest first, each with a `status` of `pending` or `booked`.

The answer to Q1, is in [DECISIONS.md](DECISIONS.md).

## What was left out

- **The screen (FR6, FR7).** There is no HTML page; the API can be tried from `/docs`.
- **Input validation beyond the field types.** These are not refused with a 422 as planned:
  - an amount of 0 is rejected by the database and returns a 500;
  - a positive card amount is accepted;
  - an empty label or reference is accepted.
- **Two payments at the same moment.** The funds check and the insert are not in one locked transaction (see DECISIONS.md).
- **Out of scope for this exercise:** creating accounts, other currencies, login, cancelling a card payment, deployment.

## What next
- The screen: the two figures, the list, and a form showing refusals and duplicates.
- Return 409 when a duplicate's details differ from the original.

## Use of AI

I used Claude (Claude Code) to plan the work, check package versions, and explain each step. Claude wrote parts of the setup:

- the database module;
- the test fixture;
- the startup code;
- the first test.

I wrote `ledger.py` (the money rules) and the test-first cycles myself, from Claude's explanations and examples. I checked the result with the test suite, and by running the project from a fresh clone following this README.
