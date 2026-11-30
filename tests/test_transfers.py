from uuid import uuid4

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_transfer_endpoint_exists():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/transfers" in response.json()["paths"]


def test_negative_transfer():
    response = client.post(
        "/transfers",
        headers={"Idempotency-Key": str(uuid4())},
        json={"sender_id": 1, "receiver_id": 2, "amount": "-100.00"},
    )
    assert response.status_code == 422


def test_zero_transfer():
    response = client.post(
        "/transfers",
        headers={"Idempotency-Key": str(uuid4())},
        json={"sender_id": 1, "receiver_id": 2, "amount": "0.00"},
    )
    assert response.status_code == 422


def test_missing_transfer_amount():
    response = client.post(
        "/transfers",
        headers={"Idempotency-Key": str(uuid4())},
        json={"sender_id": 1, "receiver_id": 2},
    )
    assert response.status_code == 422
