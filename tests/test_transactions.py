from decimal import Decimal

import pytest
from test_transfer_integration import create_customer, get_balance


def test_successful_deposit(test_client):
    customer_id = create_customer(test_client, "Deposit Customer", "5000.00")

    response = test_client.post(
        f"/customers/{customer_id}/deposit",
        json={"amount": "1000.00"},
    )

    assert response.status_code == 200

    assert get_balance(test_client, customer_id) == Decimal("6000.00")


def test_successful_withdrawal(test_client):
    customer_id = create_customer(test_client, "Withdrawal Customer", "5000.00")

    response = test_client.post(
        f"/customers/{customer_id}/withdraw",
        json={"amount": "1000.00"},
    )

    assert response.status_code == 200

    assert get_balance(test_client, customer_id) == Decimal("4000.00")


def test_insufficient_balance(test_client):
    customer_id = create_customer(test_client, "Low Balance Customer", "500.00")

    response = test_client.post(
        f"/customers/{customer_id}/withdraw",
        json={"amount": "1000.00"},
    )

    assert response.status_code == 400

    assert get_balance(test_client, customer_id) == Decimal("500.00")


@pytest.mark.parametrize("operation", ["deposit", "withdraw"])
def test_customer_not_found(test_client, operation):
    response = test_client.post(
        f"/customers/999999/{operation}",
        json={"amount": "100.00"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("amount", ["-100.00", "0.00"])
@pytest.mark.parametrize("operation", ["deposit", "withdraw"])
def test_invalid_transaction_amount(test_client, amount, operation):
    customer_id = create_customer(test_client, "Validation Customer", "5000.00")

    response = test_client.post(
        f"/customers/{customer_id}/{operation}",
        json={"amount": amount},
    )

    assert response.status_code == 422

    assert get_balance(test_client, customer_id) == Decimal("5000.00")


def test_get_customers(test_client):
    customer_id = create_customer(test_client, "List Customer", "5000.00")

    response = test_client.get("/customers")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    assert any(customer["id"] == customer_id for customer in response.json())


def test_get_missing_customer(test_client):
    response = test_client.get("/customers/999999")
    assert response.status_code == 404


def test_transaction_history(test_client):
    customer_id = create_customer(test_client, "History Customer", "5000.00")

    deposit = test_client.post(
        f"/customers/{customer_id}/deposit",
        json={"amount": "1000.00"},
    )

    assert deposit.status_code == 200

    withdrawal = test_client.post(
        f"/customers/{customer_id}/withdraw",
        json={"amount": "500.00"},
    )

    assert withdrawal.status_code == 200

    response = test_client.get(f"/customers/{customer_id}/transactions")

    assert response.status_code == 200

    transactions = response.json()

    assert len(transactions) == 2

    assert Decimal(str(transactions[0]["amount"])) == Decimal("500.00")

    assert Decimal(str(transactions[1]["amount"])) == Decimal("1000.00")


def test_empty_transaction_history(test_client):
    customer_id = create_customer(test_client, "New Customer", "5000.00")

    response = test_client.get(f"/customers/{customer_id}/transactions")

    assert response.status_code == 200
    assert response.json() == []


def test_missing_customer_transaction_history(test_client):
    response = test_client.get("/customers/999999/transactions")

    assert response.status_code == 404
