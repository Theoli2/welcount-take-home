CREATE TABLE IF NOT EXISTS accounts (
  id       INTEGER PRIMARY KEY,
  currency TEXT NOT NULL DEFAULT 'EUR'
);
CREATE TABLE IF NOT EXISTS transactions (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id   INTEGER NOT NULL REFERENCES accounts(id),
  reference    TEXT    NOT NULL,
  type         TEXT    NOT NULL CHECK (type IN ('transfer','card_pending','card_settled')),
  amount_cents INTEGER NOT NULL CHECK (amount_cents <> 0),
  label        TEXT    NOT NULL,
  received_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
  UNIQUE (account_id, reference, type)
);
-- seed at startup, safe to run every time
INSERT OR IGNORE INTO accounts (id) VALUES (1);