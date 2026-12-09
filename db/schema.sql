-- Wiremit transfers schema for SQLite
-- SQLite enforces foreign keys only when this is on
PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    id          TEXT PRIMARY KEY CHECK (length(id) = 36),
    full_name   TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    email       TEXT NOT NULL UNIQUE,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE recipients (
    id           TEXT PRIMARY KEY CHECK (length(id) = 36),
    customer_id  TEXT NOT NULL REFERENCES customers (id),
    full_name    TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    country      TEXT,
    phone        TEXT,
    created_at   TEXT NOT NULL DEFAULT (datetime('now')),
    -- Target for the composite foreign key on transfers
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id            TEXT PRIMARY KEY CHECK (length(id) = 36),
    customer_id   TEXT NOT NULL REFERENCES customers (id),
    recipient_id  TEXT NOT NULL,
    -- Money stored as integer cents to avoid float errors
    amount_cents  INTEGER NOT NULL CHECK (amount_cents BETWEEN 1000 AND 100000),
    fee_cents     INTEGER NOT NULL CHECK (fee_cents >= 0),
    total_cents   INTEGER NOT NULL,
    status        TEXT NOT NULL DEFAULT 'PENDING'
                  CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    CHECK (total_cents = amount_cents + fee_cents),
    -- Recipient must belong to the same customer
    FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id)
);

CREATE INDEX idx_recipients_customer ON recipients (customer_id);
CREATE INDEX idx_transfers_customer_created ON transfers (customer_id, created_at);
CREATE INDEX idx_transfers_status_created ON transfers (status, created_at);
