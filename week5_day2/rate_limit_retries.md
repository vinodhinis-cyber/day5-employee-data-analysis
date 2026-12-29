# Week 5 – Day 2 – Task 1: Rate Limits and Retries

## 1. What is Rate Limiting?

Rate limiting controls how many API requests a client can make within a specific period.

HTTP status codes:

- **429 – Too Many Requests:** API request limit exceeded.
- **400 – Bad Request:** Request contains invalid information.
- **401 – Unauthorized:** Authentication failed.
- **5xx – Server Errors:** Temporary server-side problems.

## 2. Exponential Backoff

Exponential backoff is a retry strategy that increases the waiting time after each failed request.

Example:

| Attempt | Waiting time |
|---|---:|
| 1 | 1 second |
| 2 | 2 seconds |
| 3 | 4 seconds |
| 4 | 8 seconds |
| 5 | 16 seconds |

Tenacity implements this using `wait_exponential(min=1, max=20)`.

## 3. What is Jitter?

1. Jitter adds a random delay to retry waiting times.
2. It prevents multiple clients from retrying simultaneously.
3. This reduces sudden traffic spikes on an API server.
4. Tenacity supports jitter through strategies such as `wait_random_exponential`.

## 4. Retry Rules

- Retry HTTP 429 errors.
- Retry HTTP 5xx server errors.
- Do not retry HTTP 400 errors.
- Do not retry HTTP 401 errors.

## 5. Implementation

Used:
- Python
- Tenacity
- `@retry`
- `wait_exponential`
- `stop_after_attempt(5)`
- `retry_if_exception`
- `before_sleep` for retry logging
- Pytest for testing

## 6. Test Results

- 429 retry simulation: successful after two failures.
- 400 error: no retry.
- 401 error: no retry.
- Retry waiting times: 1 second and 2 seconds.
