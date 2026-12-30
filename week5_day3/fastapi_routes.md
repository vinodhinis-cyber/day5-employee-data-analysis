# Week 5 Day 3 - Task 2: FastAPI Routes and Pydantic Models

## Objective
Implement FastAPI routes using path parameters, request bodies, Pydantic models, and validation.

## 1. GET /sessions/{session_id}
- Uses a path parameter called session_id.
- Returns session information.
- Tested successfully with HTTP 200 OK.

## 2. POST /chat
- Accepts a JSON request body.
- Uses the ChatRequest Pydantic model.
- Returns a ChatResponse model.
- Tested successfully with HTTP 200 OK.

Example request:
{
  "message": "Hello FastAPI"
}

## 3. Pydantic Validation
ChatRequest uses Field validation:
- Minimum message length: 1 character.
- Maximum message length: 2000 characters.

An empty message returns HTTP 422 Unprocessable Entity.

Expected validation message:
String should have at least 1 character

## 4. model_validate() and model_dump()

### model_validate()
Validates input data and creates a Pydantic model instance.

### model_dump()
Converts a Pydantic model instance into a Python dictionary.

Both methods are explicitly used in the /chat route.

## 5. X-Request-ID Middleware
Middleware adds an X-Request-ID response header.
It uses an existing request ID when provided or generates a new UUID.
Verified successfully in Swagger response headers.

## 6. Swagger UI Testing
Tested using http://127.0.0.1:8000/docs

| Endpoint | Test | Expected result |
|---|---|---|
| GET / | Root route | 200 OK |
| GET /sessions/{session_id} | Session lookup | 200 OK |
| POST /chat | Valid message | 200 OK |
| POST /chat | Empty message | 422 Unprocessable Entity |
| Response headers | X-Request-ID | Header present |

## Conclusion
Implemented and tested FastAPI routes, Pydantic request and response models, request validation, and middleware.
