from decimal import Decimal
from uuid import uuid4


def create_customer(client, name, balance):
    response = client.post("/customers", json={"name": name, "balance": balance})

    assert response.status_code == 201
    return response.json()["id"]


def get_balance(client, customer_id):
    response = client.get(f"/customers/{customer_id}")

    assert response.status_code == 200

    return Decimal(str(response.json()["balance"]))


def test_successful_transfer(test_client):

    sender_id = create_customer(test_client, "Sender", "5000.00")

    receiver_id = create_customer(test_client, "Receiver", "2000.00")

    response = test_client.post(
        "/transfers",
        headers={"Idempotency-Key": str(uuid4())},
        json={"sender_id": sender_id, "receiver_id": receiver_id, "amount": "1000.00"},
    )

    assert response.status_code in (200, 201)

    assert get_balance(test_client, sender_id) == Decimal("4000.00")

    assert get_balance(test_client, receiver_id) == Decimal("3000.00")


def test_insufficient_funds(test_client):

    sender_id = create_customer(test_client, "Sender", "500.00")

    receiver_id = create_customer(test_client, "Receiver", "2000.00")

    response = test_client.post(
        "/transfers",
        headers={"Idempotency-Key": str(uuid4())},
        json={"sender_id": sender_id, "receiver_id": receiver_id, "amount": "1000.00"},
    )

    assert response.status_code == 400

    assert get_balance(test_client, sender_id) == Decimal("500.00")

    assert get_balance(test_client, receiver_id) == Decimal("2000.00")


def test_duplicate_transfer(test_client):

    sender_id = create_customer(test_client, "Sender", "5000.00")

    receiver_id = create_customer(test_client, "Receiver", "2000.00")

    headers = {"Idempotency-Key": str(uuid4())}

    payload = {"sender_id": sender_id, "receiver_id": receiver_id, "amount": "1000.00"}

    first_response = test_client.post("/transfers", headers=headers, json=payload)

    second_response = test_client.post("/transfers", headers=headers, json=payload)

    assert first_response.status_code in (200, 201)
    assert second_response.status_code in (200, 201)

    assert first_response.json()["id"] == (second_response.json()["id"])

    assert get_balance(test_client, sender_id) == Decimal("4000.00")

    assert get_balance(test_client, receiver_id) == Decimal("3000.00")
