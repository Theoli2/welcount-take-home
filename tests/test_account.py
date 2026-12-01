def test_new_account_is_empty(client):
    response = client.get("/api/account")

    assert response.status_code == 200
    assert response.json() == {
        "balance_cents": 0,
        "available_cents": 0,
        "transactions": [],
    }
