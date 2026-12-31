# Week 5 Day 4 - Task 2: Errors and CORS

## Objective

Implement HTTP error handling, a global exception handler, and restricted Cross-Origin Resource Sharing (CORS) in FastAPI.

## 1. HTTPException Handling

The API handles these errors:

- **404 Not Found:** Returned when a session does not exist.
- **413 Payload Too Large:** Returned when a message exceeds 100 characters.
- **502 Bad Gateway:** Returned when the upstream LLM service fails.

## 2. Global Exception Handler

Errors return a consistent JSON structure:

- `error`: Error category.
- `detail`: Explanation of the error.
- `request_id`: Unique request identifier.

Example:

```json
{
  "error": "not_found",
  "detail": "Session not found",
  "request_id": "a1b2"
}
```

## 3. CORS Configuration

Only these frontend origins are allowed:

- `http://localhost:3000`
- `http://localhost:5500`

Other origins are not permitted to read API responses through browser JavaScript.

## 4. Browser Testing

**Allowed origin:**

- Opened `http://localhost:5500/cors_test.html`.
- Clicked Test Chat API.
- Received the successful fake LLM response.

**Blocked origin:**

- Opened `http://localhost:5501/cors_test.html`.
- Clicked Test Chat API.
- Browser displayed `Failed to fetch` because the origin was not allowed.

## 5. Why Not Use Wildcard Origins with Credentials?

1. Wildcard origins (`*`) allow requests from any origin and are incompatible with credentialed CORS requests.
2. Explicit trusted origins protect sensitive responses and restrict which websites can access them.

## 6. Validation Results

- Python syntax check: Passed.
- HTTP error tests: Passed.
- Successful chat test: Passed.
- Allowed CORS origin tests: Passed.
- Blocked CORS origin test: Passed.
- Total automated tests: 7 passed.
- Browser test: Allowed origin succeeded; blocked origin was rejected.

## Conclusion

Implemented HTTPException handling, a global JSON error handler with request IDs, and restricted CORS middleware. Verified the behavior using automated tests and real browser requests.