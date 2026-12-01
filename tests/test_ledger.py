def post(client, amount_cents, type="transfer", reference="t1", label="Test"):
    return client.post(
        "/api/transactions",
        json={
            "amount_cents": amount_cents,
            "label": label,
            "reference": reference,
            "type": type,
        }
    )


def figures(client):
    body = client.get("/api/account").json()
    return body["balance_cents"], body["available_cents"]


def test_fr1_transfer_in_raises_both_figures(client):
    response = post(client, 10000)

    assert response.status_code == 201
    assert figures(client) == (10000, 10000)


def test_fr8_payment_refused_when_available_would_go_below_zero(client):
    post(client, 10000, reference="in")

    response = post(client, -15000, reference="out")

    assert response.status_code == 409
    assert response.json()["detail"].startswith("Payment refused")
    assert figures(client) == (10000, 10000)
    transactions = client.get("/api/account").json()["transactions"]
    assert len(transactions) == 1


def test_fr9_same_message_twice_counted_once(client):
    first = post(client, 10000, reference="in")
    response = post(client, 10000, reference="in")

    assert first.status_code == 201
    assert response.status_code == 200
    assert response.json()["duplicate"] is True
    assert response.json()["transaction"] == first.json()["transaction"]
    assert figures(client) == (10000, 10000)
    transactions = client.get("/api/account").json()["transactions"]
    assert len(transactions) == 1


def test_fr3_pending_lowers_available_only(client):
    post(client, 10000, reference="in")

    response = post(client, -3000, type="card_pending", reference="A")

    assert response.status_code == 201
    assert figures(client) == (10000, 7000)


def test_fr2_refusal_uses_available_not_balance(client):
    post(client, 10000, reference="in")
    post(client, -8000, type="card_pending", reference="A")

    response = post(client, -5000, reference="out")

    assert response.status_code == 409
    assert figures(client) == (10000, 2000)


def test_duplicate_checked_before_funds(client):
    post(client, 10000, reference="in")
    post(client, -8000, reference="out")

    response = post(client, -8000, reference="out")
    assert response.status_code == 200
    assert figures(client) == (2000, 2000)


def test_fr3_settlement_replaces_pending(client):
    post(client, 10000, reference="in")
    post(client, -3000, type="card_pending", reference="A")

    response = post(client, -3500, type="card_settled", reference="A")
    assert response.status_code == 201
    assert response.json()["duplicate"] is False
    assert figures(client) == (6500, 6500)


def test_settlement_without_pending_refused(client):
    post(client, 10000, reference="in")

    response = post(client, -3500, type="card_settled", reference="A")
    
    assert response.status_code == 409
    assert response.json()["detail"].startswith("Settlement refused")
    assert figures(client) == (10000, 10000)
    transactions = client.get("/api/account").json()["transactions"]
    assert len(transactions) == 1


def test_q1_larger_settlement_accepted_then_blocks_payments(client):
    post(client, 10000, reference="in")
    post(client, -3000, type="card_pending", reference="A")

    response1 = post(client, -12000, type="card_settled", reference="A")
    
    assert response1.status_code == 201
    assert figures(client) == (-2000, -2000)

    response2 = post(client, -1000, type="card_pending", reference="B")
    assert response2.status_code == 409
    assert figures(client) == (-2000, -2000)


def test_list_newest_first_with_pending_status(client):
    post(client, 10000, reference="in")
    post(client, -3000, type="card_pending", reference="A")
    post(client, -2000, type="card_pending", reference="B")
    post(client, -3500, type="card_settled", reference="A")

    transactions = client.get("/api/account").json()["transactions"]

    assert [(t["reference"], t["type"], t["status"]) for t in transactions] == [
        ("A", "card_settled", "booked"),
        ("B", "card_pending", "pending"),
        ("in", "transfer", "booked"),
    ]