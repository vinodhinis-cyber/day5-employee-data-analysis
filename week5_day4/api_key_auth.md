# Week 5 Day 4 – Task 1: API Key Authentication

## Objective

Implement API key authentication in FastAPI using the `x-api-key` request header, environment variables, SHA-256 hashing, SQLite, and `secrets.compare_digest`.

## 1. API Key Configuration

Two API keys are generated and stored in the root `.env` file:

- `USER1_API_KEY`
- `USER2_API_KEY`

The `.env` file is excluded from Git using `.gitignore`.

## 2. Authentication Dependency

The `verify_api_key` dependency:

- Reads the `x-api-key` header.
- Returns HTTP 401 when the key is missing.
- Hashes the supplied key using SHA-256.
- Compares the hash with stored hashes using `secrets.compare_digest`.
- Returns HTTP 403 when the key is invalid.
- Returns the authenticated user ID when valid.

## 3. Database Storage

SQLite stores two user records containing:

- User ID
- SHA-256 API key hash
- Request counter

Plaintext API keys are not stored in the database.

## 4. Route Protection

| Endpoint | Authentication |
|---|---|
| GET `/health` | Public |
| POST `/chat` | Required |
| GET `/admin/request-counts` | Required |

## 5. Request Counter

Each successful authentication increments the corresponding user's request counter.

The request-count endpoint displays the individual counts.

## 6. Test Results

Command:

`pytest week5_day4/test_api_key_auth.py -v`

Result: **7 tests passed**

Test coverage:

- Public health endpoint
- Missing key returns 401
- Invalid key returns 403
- Valid key returns 200
- Second user authentication
- Hashed key storage
- Per-key request counters

## 7. Key Concepts

`secrets.compare_digest` provides constant-time comparison to reduce timing-based information leakage.

Hashing allows the database to store API key hashes instead of plaintext secrets.