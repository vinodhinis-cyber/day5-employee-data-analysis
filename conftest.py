"""Reusable fixtures for Week 5 Day 4 Task 2."""

import pytest
from fastapi.testclient import TestClient

from app import app, get_database, get_llm


class MockLLM:
    """Mock LLM that avoids real API calls."""

    async def generate(self, message: str) -> str:
        return f"Mocked reply: {message}"


@pytest.fixture
def mock_database():
    """Provide an isolated in-memory test database."""
    return {
        "sessions": {
            "demo": {
                "session_id": "demo",
                "user_id": "user1",
            }
        }
    }


@pytest.fixture
def mock_llm():
    """Provide a mock LLM dependency."""
    return MockLLM()


@pytest.fixture
def client(mock_database, mock_llm):
    """Create a TestClient with dependency overrides."""

    app.dependency_overrides[get_database] = lambda: mock_database
    app.dependency_overrides[get_llm] = lambda: mock_llm

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def valid_headers():
    """Provide valid test authentication headers."""
    return {"x-api-key": "test-secret-key"}
