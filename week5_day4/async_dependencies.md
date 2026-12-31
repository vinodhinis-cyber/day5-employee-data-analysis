# Week 5 Day 4 - Task 1: Async Routes and Dependency Injection

## Objective

Implement asynchronous FastAPI routes and dependency injection
using Depends().

## 1. Async Chat Route

- The chat endpoint uses async def.
- The LLM generate() method is asynchronous.
- The route uses await to call the LLM client.

## 2. Dependencies

Three dependencies are implemented:

- get_llm_client(): Provides the shared LLM client.
- get_db(): Creates and closes a database demo session.
- get_settings(): Provides application settings.

FastAPI Depends() injects these dependencies into the chat route.

## 3. Shared LLM Client

The LLM client is created once during application startup
using the lifespan function.

The same client instance is reused across requests instead
of creating a new client for every request.

The shared-client test verifies that both requests use
the same client ID.

## 4. Dependency Override Test

The test replaces get_llm_client() with a fake LLM client.

The fake client returns a test response without calling
an external API.

Test result:
- Shared client test: PASSED
- Fake client override test: PASSED

## 5. What Dependency Injection Gives You

1. It provides required objects to a function automatically.
2. It avoids creating duplicate resources in every request.
3. It makes testing easier by allowing fake dependencies.
4. It improves code reuse and makes applications easier to maintain.

## 6. Validation

- Python syntax check: Passed
- Pytest: 2 passed
- Ruff: Passed
- Black: Passed

## Conclusion

Implemented async FastAPI routes, shared LLM client management,
database session dependency, application settings dependency,
and dependency override testing.