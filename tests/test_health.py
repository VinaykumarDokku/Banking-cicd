from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "banking-api",
    }


def test_readiness_check():
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }


def test_readiness_database_failure():
    with patch(
        "main.engine.connect",
        side_effect=SQLAlchemyError("Database unavailable"),
    ):
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"] == "Database unavailable"


def test_request_id_header():
    response = client.get("/health")

    assert "x-request-id" in response.headers
    assert response.headers["x-request-id"]


def test_process_time_header():
    response = client.get("/health")

    assert "x-process-time" in response.headers
    assert float(response.headers["x-process-time"]) >= 0
