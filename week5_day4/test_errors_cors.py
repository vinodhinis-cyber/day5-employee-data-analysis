"""Tests for Week 5 Day 4 - Task 2: Errors and CORS."""

from fastapi.testclient import TestClient

from week5_day4.errors_cors import app


def test_session_not_found_returns_404():
    with TestClient(app) as client:
        response = client.get(
            "/sessions/unknown",
            headers={"X-Request-ID": "a1b2"},
        )

    assert response.status_code == 404
    assert response.json() == {
        "error": "not_found",
        "detail": "Session not found",
        "request_id": "a1b2",
    }


def test_message_too_long_returns_413():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"message": "A" * 101},
        )

    assert response.status_code == 413
    assert response.json()["error"] == "payload_too_large"
    assert response.json()["detail"] == "Message is too long"
    assert "request_id" in response.json()


def test_upstream_failure_returns_502():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"message": "upstream-fail"},
        )

    assert response.status_code == 502
    assert response.json()["error"] == "upstream_error"
    assert response.json()["detail"] == "Upstream LLM service failed"


def test_successful_chat():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"message": "Hello"},
        )

    assert response.status_code == 200
    assert response.json()["reply"] == "Fake LLM response: Hello"


def test_allowed_cors_origin():
    with TestClient(app) as client:
        response = client.options(
            "/chat",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_second_allowed_cors_origin():
    with TestClient(app) as client:
        response = client.options(
            "/chat",
            headers={
                "Origin": "http://localhost:5500",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5500"


def test_blocked_cors_origin():
    with TestClient(app) as client:
        response = client.options(
            "/chat",
            headers={
                "Origin": "http://localhost:4000",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert "access-control-allow-origin" not in response.headers
