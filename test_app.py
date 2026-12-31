"""Tests for the Week 5 Day 4 TestClient application."""


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# Authentication: three cases


def test_auth_missing_key(client):
    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 401
    assert response.json()["detail"] == "API key is missing"


def test_auth_invalid_key(client):
    response = client.post(
        "/chat",
        json={"message": "Hello"},
        headers={"x-api-key": "wrong-key"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Invalid API key"


def test_auth_valid_key(client, valid_headers):
    response = client.get(
        "/sessions/demo",
        headers=valid_headers,
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "demo"


# Request validation


def test_validation_empty_message(client, valid_headers):
    response = client.post(
        "/chat",
        json={"message": ""},
        headers=valid_headers,
    )

    assert response.status_code == 422


# Chat success with mocked LLM


def test_chat_success_with_mocked_llm(client, valid_headers):
    response = client.post(
        "/chat",
        json={"message": "Hello"},
        headers=valid_headers,
    )

    assert response.status_code == 200
    assert response.json() == {"reply": "Mocked reply: Hello"}


# Session not found


def test_session_not_found(client, valid_headers):
    response = client.get(
        "/sessions/missing",
        headers=valid_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"


# Custom error handler


def test_error_handler_response(client, valid_headers):
    response = client.get(
        "/sessions/missing",
        headers=valid_headers,
    )

    assert response.status_code == 404
    assert response.json()["error"] == "http_error"
    assert response.json()["detail"] == "Session not found"


# Database dependency override


def test_database_dependency_override(client, valid_headers):
    response = client.get(
        "/sessions/demo",
        headers=valid_headers,
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == "user1"
