import pytest
from fastapi.testclient import TestClient

from app.main import create_app

# Fixed ids from db/seed.sql
TENDAI = "11111111-1111-4111-8111-111111111111"
RUDO = "22222222-2222-4222-8222-222222222222"
CHIPO = "44444444-4444-4444-8444-444444444444"  # no transfers
TENDAI_RECIPIENT = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1"
RUDO_RECIPIENT = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1"
PENDING_TRANSFER = "10000000-0000-4000-8000-000000000002"
PAID_TRANSFER = "10000000-0000-4000-8000-000000000001"
UNKNOWN_ID = "99999999-9999-4999-8999-999999999999"


def transfer_body(**overrides) -> dict:
    body = {"customerId": TENDAI, "recipientId": TENDAI_RECIPIENT, "amount": "100.00"}
    body.update(overrides)
    return body


def assert_error(response, status_code: int, text: str) -> None:
    assert response.status_code == status_code
    body = response.json()
    assert set(body) == {"error", "details"}
    assert text in body["error"]


# Health


@pytest.mark.parametrize("path", ["/v1/health", "/health"])
def test_health_ok_on_versioned_and_alias_paths(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_503_when_database_missing(tmp_path, monkeypatch):
    missing = tmp_path / "missing.db"
    monkeypatch.setenv("DATABASE_PATH", str(missing))
    with TestClient(create_app()) as client:
        response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "error"
    # mode=rw must not create an empty file
    assert not missing.exists()


def test_other_endpoints_return_503_when_database_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "missing.db"))
    with TestClient(create_app()) as client:
        response = client.get(f"/transfers/{PAID_TRANSFER}")
    assert_error(response, 503, "database unavailable")


# Create transfer


@pytest.mark.parametrize(
    ("amount", "fee", "total"),
    [
        ("10.00", "2.00", "12.00"),
        ("100.00", "3.00", "103.00"),
        ("123.45", "3.70", "127.15"),
        ("1000.00", "30.00", "1030.00"),
        (50, "2.00", "52.00"),
    ],
)
def test_create_transfer_computes_fee_and_total(client, amount, fee, total):
    response = client.post("/v1/transfers", json=transfer_body(amount=amount))
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert body["fee"] == fee
    assert body["total"] == total
    assert body["customerId"] == TENDAI
    assert body["recipientId"] == TENDAI_RECIPIENT
    assert body["createdAt"].endswith("Z")


def test_created_transfer_can_be_fetched(client):
    created = client.post("/transfers", json=transfer_body()).json()
    response = client.get(f"/v1/transfers/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_create_accepts_uppercase_uuids(client):
    body = transfer_body(customerId=TENDAI.upper(), recipientId=TENDAI_RECIPIENT.upper())
    response = client.post("/transfers", json=body)
    assert response.status_code == 201
    assert response.json()["customerId"] == TENDAI


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (transfer_body(amount=5), "between 10 and 1000"),
        (transfer_body(amount="9.99"), "between 10 and 1000"),
        (transfer_body(amount="1000.01"), "between 10 and 1000"),
        (transfer_body(amount=0), "between 10 and 1000"),
        (transfer_body(amount=-50), "between 10 and 1000"),
        (transfer_body(amount="10.005"), "2 decimal places"),
        (transfer_body(amount="NaN"), "finite number"),
        (transfer_body(amount="abc"), "amount"),
        (transfer_body(amount=True), "must be a number"),
        (transfer_body(customerId="not-a-uuid"), "customerId"),
        (transfer_body(recipientId=123), "recipientId"),
        ({"customerId": TENDAI, "recipientId": TENDAI_RECIPIENT}, "amount: Field required"),
        (transfer_body(fee="0.00"), "fee"),
    ],
    ids=[
        "amount-5", "amount-9.99", "amount-1000.01", "amount-zero", "amount-negative",
        "three-decimals", "nan", "text-amount", "boolean-amount", "bad-customer-uuid",
        "number-recipient", "missing-amount", "client-sent-fee",
    ],
)
def test_create_rejects_invalid_input_with_400(client, body, message):
    response = client.post("/v1/transfers", json=body)
    assert_error(response, 400, message)


def test_create_rejects_malformed_json(client):
    response = client.post(
        "/transfers", content="{not json", headers={"content-type": "application/json"}
    )
    assert_error(response, 400, "not valid JSON")


def test_create_unknown_customer_returns_404(client):
    response = client.post("/transfers", json=transfer_body(customerId=UNKNOWN_ID))
    assert_error(response, 404, "customer not found")


def test_create_unknown_recipient_returns_404(client):
    response = client.post("/transfers", json=transfer_body(recipientId=UNKNOWN_ID))
    assert_error(response, 404, "recipient not found")


def test_create_with_another_customers_recipient_returns_400(client):
    response = client.post("/transfers", json=transfer_body(recipientId=RUDO_RECIPIENT))
    assert_error(response, 400, "does not belong")


def test_invalid_create_saves_nothing(client):
    before = len(client.get(f"/customers/{TENDAI}/transfers").json())
    client.post("/transfers", json=transfer_body(amount=5))
    client.post("/transfers", json=transfer_body(recipientId=RUDO_RECIPIENT))
    assert len(client.get(f"/customers/{TENDAI}/transfers").json()) == before


# Get transfer


def test_get_seeded_transfer(client):
    response = client.get(f"/transfers/{PAID_TRANSFER}")
    assert response.status_code == 200
    body = response.json()
    assert body["amount"] == "100.00"
    assert body["fee"] == "3.00"
    assert body["status"] == "PAID"


@pytest.mark.parametrize("transfer_id", [UNKNOWN_ID, "not-a-uuid"])
def test_get_missing_or_malformed_transfer_returns_404(client, transfer_id):
    assert_error(client.get(f"/v1/transfers/{transfer_id}"), 404, "transfer not found")


# Cancel transfer


def test_cancel_pending_then_second_cancel_conflicts(client):
    first = client.patch(f"/v1/transfers/{PENDING_TRANSFER}/cancel")
    assert first.status_code == 200
    assert first.json()["status"] == "CANCELLED"

    second = client.patch(f"/v1/transfers/{PENDING_TRANSFER}/cancel")
    assert_error(second, 409, "only PENDING")

    stored = client.get(f"/transfers/{PENDING_TRANSFER}").json()
    assert stored["status"] == "CANCELLED"


def test_cancel_paid_transfer_returns_409(client):
    assert_error(client.patch(f"/transfers/{PAID_TRANSFER}/cancel"), 409, "PAID")


@pytest.mark.parametrize("transfer_id", [UNKNOWN_ID, "not-a-uuid"])
def test_cancel_unknown_transfer_returns_404(client, transfer_id):
    assert_error(client.patch(f"/transfers/{transfer_id}/cancel"), 404, "transfer not found")


def test_new_transfer_can_be_cancelled(client):
    created = client.post("/transfers", json=transfer_body()).json()
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


# List customer transfers


def test_list_is_newest_first(client):
    response = client.get(f"/v1/customers/{TENDAI}/transfers")
    assert response.status_code == 200
    dates = [t["createdAt"] for t in response.json()]
    assert len(dates) == 5
    assert dates == sorted(dates, reverse=True)


def test_list_puts_just_created_transfer_first(client):
    created = client.post("/transfers", json=transfer_body()).json()
    listed = client.get(f"/customers/{TENDAI}/transfers").json()
    assert listed[0]["id"] == created["id"]


def test_list_only_returns_that_customers_transfers(client):
    listed = client.get(f"/customers/{RUDO}/transfers").json()
    assert listed
    assert {t["customerId"] for t in listed} == {RUDO}


@pytest.mark.parametrize(
    ("status", "expected_count"),
    [("PENDING", 2), ("PAID", 2), ("FAILED", 1), ("CANCELLED", 0), ("pending", 2)],
)
def test_list_status_filter(client, status, expected_count):
    response = client.get(f"/customers/{TENDAI}/transfers", params={"status": status})
    assert response.status_code == 200
    listed = response.json()
    assert len(listed) == expected_count
    assert all(t["status"] == status.upper() for t in listed)


def test_list_invalid_status_returns_400(client):
    response = client.get(f"/customers/{TENDAI}/transfers", params={"status": "DONE"})
    assert_error(response, 400, "status must be one of")


def test_list_customer_with_no_transfers_is_empty(client):
    response = client.get(f"/customers/{CHIPO}/transfers")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("customer_id", [UNKNOWN_ID, "not-a-uuid"])
def test_list_unknown_customer_returns_404(client, customer_id):
    assert_error(client.get(f"/customers/{customer_id}/transfers"), 404, "customer not found")


# Docs


def test_openapi_lists_only_versioned_paths(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "/v1/transfers" in paths
    assert "/transfers" not in paths


# Web page


def test_frontend_served_at_root_without_hiding_api(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "Wiremit Transfers" in page.text
    assert client.get("/js/config.js").status_code == 200
    # API alias still wins over the static mount
    assert client.get("/health").json() == {"status": "ok"}
