"""Tests for async routes and dependency injection."""

from fastapi.testclient import TestClient

from week5_day4.async_dependencies import (
    app,
    get_llm_client,
)


class FakeLLMClient:
    """Fake LLM client used for testing."""

    async def generate(self, message: str) -> str:
        return f"Test response: {message}"


def test_shared_llm_client():
    """Verify that the same LLM client is shared across requests."""

    with TestClient(app) as client:
        first = client.post("/chat", json={"message": "Hello"})
        second = client.post("/chat", json={"message": "Hi"})

        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["client_id"] == second.json()["client_id"]


def test_dependency_override_with_fake_client():
    """Verify that the real dependency can be replaced with a fake."""

    fake_client = FakeLLMClient()

    app.dependency_overrides[get_llm_client] = lambda: fake_client

    try:
        with TestClient(app) as client:
            response = client.post(
                "/chat",
                json={"message": "Hello AI"},
            )

        assert response.status_code == 200
        assert response.json()["reply"] == "Test response: Hello AI"
    finally:
        app.dependency_overrides.clear()
