import hashlib
import sqlite3

import pytest
from fastapi.testclient import TestClient

from week5_day4 import api_key_auth


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Create an isolated test database and test API keys."""
    database_path = tmp_path / "test_api_keys.db"

    monkeypatch.setattr(api_key_auth, "DATABASE_PATH", database_path)
    monkeypatch.setenv("USER1_API_KEY", "test-user-one-secret")
    monkeypatch.setenv("USER2_API_KEY", "test-user-two-secret")

    with TestClient(api_key_auth.app) as test_client:
        yield test_client


def test_health_is_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_api_key_returns_401(client):
    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 401
    assert response.json()["detail"] == "API key is missing"


def test_invalid_api_key_returns_403(client):
    response = client.post(
        "/chat",
        json={"message": "Hello"},
        headers={"x-api-key": "wrong-secret"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid API key"


def test_valid_api_key_returns_200(client):
    response = client.post(
        "/chat",
        json={"message": "Hello"},
        headers={"x-api-key": "test-user-one-secret"},
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == "user1"
    assert response.json()["reply"] == "Demo response: Hello"


def test_second_user_authenticates(client):
    response = client.post(
        "/chat",
        json={"message": "Hi"},
        headers={"x-api-key": "test-user-two-secret"},
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == "user2"


def test_database_stores_hashes_not_plaintext(client):
    with sqlite3.connect(api_key_auth.DATABASE_PATH) as connection:
        rows = connection.execute("SELECT user_id, key_hash FROM api_users").fetchall()

    assert len(rows) == 2

    stored_hashes = {row[1] for row in rows}

    assert hashlib.sha256(b"test-user-one-secret").hexdigest() in stored_hashes

    assert hashlib.sha256(b"test-user-two-secret").hexdigest() in stored_hashes

    assert "test-user-one-secret" not in stored_hashes
    assert "test-user-two-secret" not in stored_hashes


def test_request_counter_increments_per_key(client):
    headers_one = {"x-api-key": "test-user-one-secret"}
    headers_two = {"x-api-key": "test-user-two-secret"}

    client.post("/chat", json={"message": "One"}, headers=headers_one)
    client.post("/chat", json={"message": "Two"}, headers=headers_one)
    client.post("/chat", json={"message": "Three"}, headers=headers_two)

    response = client.get("/admin/request-counts", headers=headers_one)

    assert response.status_code == 200

    counts = {
        item["user_id"]: item["request_count"] for item in response.json()["counts"]
    }

    # Three chat/count requests by user1, plus this count request.
    assert counts["user1"] == 3
    assert counts["user2"] == 1
