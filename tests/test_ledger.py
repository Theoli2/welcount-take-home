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