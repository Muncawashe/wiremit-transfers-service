# Wiremit Transfers Service

[![CI](https://github.com/Muncawashe/wiremit-transfers-service/actions/workflows/ci.yml/badge.svg)](https://github.com/Muncawashe/wiremit-transfers-service/actions/workflows/ci.yml)

The first version of Wiremit's transfers service. Customers send USD to recipients they have saved. Wiremit charges **3% of the amount, minimum USD 2.00**, and the customer pays amount plus fee. Amounts must be between USD 10 and USD 1,000.

**Stack:** Python 3.12, FastAPI, SQLite (standard-library `sqlite3`), pytest, Docker, GitHub Actions. There is also a small HTML/CSS/JS page with no build step.

## Where I focused and why

I focused on **backend and DevOps**:

- **Backend:** strict validation with one consistent error shape, correct money handling (`Decimal` in the code, integer cents in the database), an atomic cancel, and **74 automated tests** (23 fee unit tests and 51 API tests).
- **DevOps:** one-command start with Docker Compose, a non-root container with a health check, and CI that runs the tests and then builds the image and **smoke-tests the running container** on every push.

A transfers service is mostly about getting money and state changes right. That is where bugs cost real money, so I spent most of my time there. The database work is careful too: the constraints make bad data impossible, not just unlikely. The web page is deliberately simple.

## Quick start

You need Docker with Compose v2.24 or newer.

```bash
git clone https://github.com/Muncawashe/wiremit-transfers-service.git
cd wiremit-transfers-service
cp .env.example .env          # optional; defaults work without it
docker compose up --build
```

Then open:

| URL | What |
|---|---|
| http://localhost:8000/ | Web page: create, list, filter and cancel transfers |
| http://localhost:8000/docs | Interactive API docs (Swagger UI) |
| http://localhost:8000/health | Health check |

On first start the container builds the SQLite database from `db/schema.sql` and loads `db/seed.sql`. The file lives in a named Docker volume, so data survives restarts.

```bash
docker compose exec api python db/run_queries.py   # show results of the three SQL queries
docker compose down -v                              # stop and wipe the data (fresh seed next start)
```

### Running without Docker

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r backend/requirements-dev.txt
export DATABASE_PATH=./data/wiremit.db              # Windows PowerShell: $env:DATABASE_PATH="./data/wiremit.db"
python db/init_db.py                                # create and seed the database
uvicorn app.main:app --app-dir backend --reload
```

## Running the tests

```bash
pip install -r backend/requirements-dev.txt
cd backend
pytest
```

The tests need no running server or database. Each test builds a fresh SQLite file from `schema.sql` and `seed.sql` in a temporary folder, so tests are isolated and can run in any order. CI runs the same command on every push and pull request.

## API

All routes are served under **`/v1`**, the main versioned API shown in `/docs`. The same routes also work **without the prefix**, because the brief lists the paths that way. Those unversioned aliases are hidden from the docs.

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/v1/health` | 200 `{"status": "ok"}` | 503 if the database can't be reached |
| POST | `/v1/transfers` | 201 + the new PENDING transfer | 400 invalid input or recipient belongs to another customer; 404 unknown customer or recipient |
| GET | `/v1/transfers/{id}` | 200 + transfer | 404 not found |
| PATCH | `/v1/transfers/{id}/cancel` | 200 + cancelled transfer | 404 not found; 409 not PENDING |
| GET | `/v1/customers/{id}/transfers?status=` | 200 + list, newest first | 400 invalid status; 404 unknown customer |

**Create a transfer**

```bash
curl -X POST http://localhost:8000/v1/transfers \
  -H "Content-Type: application/json" \
  -d '{"customerId": "b26f4f94-59c3-4c6d-b77e-fd163340b368",
       "recipientId": "21a51d63-e82a-42ad-afe1-a6eaffbed22e",
       "amount": "123.45"}'
```

```json
{
  "id": "4a08f0c9-70f3-4756-82cc-90ad479718b7",
  "customerId": "b26f4f94-59c3-4c6d-b77e-fd163340b368",
  "recipientId": "21a51d63-e82a-42ad-afe1-a6eaffbed22e",
  "amount": "123.45",
  "fee": "3.70",
  "total": "127.15",
  "status": "PENDING",
  "createdAt": "2026-12-09T08:58:42Z"
}
```

**Errors** always have the same shape:

```json
{"error": "amount: must be between 10 and 1000 USD",
 "details": [{"field": "amount", "message": "must be between 10 and 1000 USD"}]}
```

The request is rejected with 400 for: missing fields, wrong types, ids that aren't UUIDs, amounts outside 10–1000, more than 2 decimal places, zero or negative amounts, NaN, booleans, malformed JSON, and unknown extra fields. Extra fields include `fee`, because fee and total are only ever calculated on the server.

**Demo ids** (from `db/seed.sql`):

| Customer | Customer id | Recipient | Recipient id |
|---|---|---|---|
| Tendai Moyo | `b26f4f94-59c3-4c6d-b77e-fd163340b368` | Nyasha Moyo | `21a51d63-e82a-42ad-afe1-a6eaffbed22e` |
| | | Tatenda Moyo | `8efaadcc-5cce-4c9e-ab1b-65b7683b2766` |
| Rudo Ncube | `4db49261-ef04-4cdc-a48e-9cd99d48e1e3` | Kudzai Ncube | `d0ab6092-e1b1-452b-8e47-b792992005d7` |
| Tinotenda Chivhera | `d6e64687-bf3f-4c92-8298-0b85dded71d0` | Tafadzwa Chivhera | `246e7a55-0489-4889-9a65-2c73cc8519a6` |
| | | Simba Chivhera | `479facd1-a9fd-4bf5-96d2-a9440485ac00` |
| Chipo Sibanda | `b37ba5df-a9da-4b9b-ac88-f5a9a414e6b3` | none, and no transfers | |

PENDING transfer for the cancel demo: `b5131e18-fe7b-4698-afbf-53f2ccb19030`.

## Database (Task 1)

- `db/schema.sql`: `customers`, `recipients` and `transfers`, with these constraints:
  - `CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED'))`
  - `CHECK (amount_cents BETWEEN 1000 AND 100000)` and `CHECK (total_cents = amount_cents + fee_cents)`
  - a **composite foreign key** `(recipient_id, customer_id) → recipients (id, customer_id)`, so the database itself guarantees that a transfer's recipient belongs to its customer
  - indexes on `(customer_id, created_at)` and `(status, created_at)` for the list endpoint and query (a)
- `db/seed.sql`: 4 customers, 5 recipients and 12 transfers covering all four statuses. Dates are relative to `now`, so the queries return rows on any day.
- `db/queries.sql`:
  - (a) PENDING transfers older than 1 hour, with names
  - (b) this month's total amount and fees per customer, highest first
  - (c) customers who never sent a transfer

## The fee calculation (Task 2)

`backend/app/fees.py`: `fee = max(amount × 0.03, 2.00)`, rounded half up to the cent, using `Decimal`.

Bugs fixed in the original:

1. `amount * 0.3` charged **30%**, not 3%. It should be `0.03`.
2. `fee == 2` is a **comparison**, not an assignment, so the USD 2.00 minimum was never applied.
3. `round(fee)` rounded to **whole dollars**, so a fee of 3.70 became 4.
4. **Float arithmetic** is inexact for money (for example, `0.1 + 0.2 != 0.3`). The fix uses `Decimal`, built from strings, with explicit `ROUND_HALF_UP`.

The tests cover the five cases from the brief, the minimum-fee boundary (66.66 / 66.67 / 66.68 / 66.84), rounding cases, and string, int, Decimal and float input.

## Assumptions

- **SQLite instead of PostgreSQL.** The brief allows SQLite if PostgreSQL can't be run, and no local PostgreSQL server was available. Because the database is a file, Compose has a single `api` service plus a volume, with no separate DB container. The SQL is kept close to standard so moving to PostgreSQL is straightforward.
- **Money is stored as integer cents** (`amount_cents`, `fee_cents`, `total_cents`), because SQLite has no exact decimal type. The API uses `Decimal` and returns money as **2-decimal strings** (`"3.70"`), so no client parses it as a float. Requests accept `amount` as a JSON number or a numeric string.
- **The amount range is inclusive:** 10.00 and 1000.00 are both valid.
- **Invalid input returns 400**, as the brief asks, not FastAPI's default 422.
- **Unknown customer or recipient returns 404.** A recipient that belongs to a different customer returns 400, because the request itself is invalid.
- **A malformed UUID in the URL returns 404**, not 400, because no resource can exist at that id.
- **Query (b) counts PENDING and PAID only.** FAILED and CANCELLED transfers move no money, so they are excluded. "This month" means the current calendar month in UTC.
- **All timestamps are UTC**, stored as `YYYY-MM-DD HH:MM:SS` and returned as ISO 8601 with `Z`.
- `?status=` is case-insensitive (`pending` works).
- **The web page reads its customer and recipient list from `frontend/js/config.js`**, which mirrors the seed data, because the brief doesn't ask for customer or recipient endpoints. Its fee preview is display-only; the server's fee is the one that counts.
- **No authentication.** Anyone who can reach the API can act for any customer. That is acceptable for a first version running locally, but not for production.

### Design notes

- **No ORM.** The SQL is visible in `backend/app/repository.py` and always parameterised. Routes only handle HTTP, the fee logic lives only in `fees.py`, and all settings and constants live in `config.py`.
- **Cancel is a single atomic statement:** `UPDATE … WHERE id = ? AND status = 'PENDING' RETURNING *`. Two simultaneous cancels can't both succeed. If no row is updated, the API checks whether the transfer exists to choose between 404 and 409.
- **The database is opened with `mode=rw`**, so a missing file fails loudly. A plain `connect()` would silently create an empty database and `/health` would wrongly report ok.
- **`PRAGMA foreign_keys = ON` runs on every connection**, because SQLite ignores foreign keys without it.
- `httpx2` is used for FastAPI's test client, because the current Starlette marks `httpx` as deprecated for it.

## What I didn't finish

- Endpoints to create and list customers and recipients. They aren't in the brief, but the web page currently relies on fixed demo ids.
- The web page has no automated browser tests. The fee preview maths was checked against the backend by hand.
- Pagination on the customer transfer list.

## What I would do next

1. **PostgreSQL in production**, with proper `NUMERIC`/`UUID`/`TIMESTAMPTZ` types and migrations (Alembic or plain versioned SQL).
2. **Authentication and authorisation**, so customers can only see and act on their own transfers.
3. **Idempotency keys** on `POST /transfers`, so a retried request never creates a duplicate transfer.
4. **Pagination** and date filters on the list endpoint.
5. **Rate limiting and structured JSON logging** with request ids, plus metrics.
6. **A real payment-provider integration**, moving transfers to PAID or FAILED through webhooks, with an audit trail of status changes.
7. **Customer and recipient endpoints**, and a web page that uses them.

## Project layout

```
db/            schema.sql, seed.sql, queries.sql, init_db.py, run_queries.py
backend/       FastAPI app (app/), tests (tests/), Dockerfile, requirements
frontend/      index.html, css/, js/ (served by FastAPI at /)
.github/       CI workflow
```
