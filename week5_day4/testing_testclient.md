
# Week 5 Day 4 - Task 2: Testing with TestClient

## Objective
Test a FastAPI application using pytest, TestClient, dependency overrides, reusable fixtures, and coverage.

## Files
- `app.py` - FastAPI application.
- `conftest.py` - Reusable pytest fixtures.
- `test_app.py` - Automated API tests.
- `week5_day4/testing_testclient.md` - Task documentation.

## Testing Approach
- Used FastAPI TestClient to test HTTP endpoints.
- Used `app.dependency_overrides` to replace the database and LLM dependencies.
- Used a mock LLM to avoid external API calls.
- Used reusable fixtures for the test client, database, LLM, and authentication headers.

## Test Cases
1. Health endpoint returns HTTP 200.
2. Missing API key returns HTTP 401.
3. Invalid API key returns HTTP 403.
4. Valid API key allows access.
5. Empty chat message returns HTTP 422.
6. Chat succeeds with a mocked LLM.
7. Missing session returns HTTP 404.
8. Custom HTTP error handler returns the expected JSON.
9. Database dependency override works.

## Test Results
- Tests passed: 9
- Tests failed: 0
- Code coverage: 92%
- Required coverage: 80%
- Expected coverage: 84%

Command:
`pytest --cov=app test_app.py`

## Concepts Learned
- TestClient: sends HTTP requests to FastAPI during tests.
- Mocking: replaces external services with predictable test implementations.
- Fixtures: reusable test setup and cleanup.
- Dependency overrides: replaces application dependencies during tests.
- Coverage: measures how much application code is executed by tests.
