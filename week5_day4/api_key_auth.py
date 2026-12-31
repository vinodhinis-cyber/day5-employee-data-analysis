"""
Week 5 Day 4 - Task 1: API Key Authentication

Run:
    uvicorn week5_day4.api_key_auth:app --reload --port 8002
"""

import hashlib
import os
import secrets
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "api_keys.db"

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def hash_api_key(api_key: str) -> str:
    """Return the SHA-256 hash of an API key."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def get_connection() -> sqlite3.Connection:
    """Create a database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the users table and register two users."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS api_users (
                user_id TEXT PRIMARY KEY,
                key_hash TEXT UNIQUE NOT NULL,
                request_count INTEGER NOT NULL DEFAULT 0
            )
            """
        )

        for user_id, env_name in (
            ("user1", "USER1_API_KEY"),
            ("user2", "USER2_API_KEY"),
        ):
            api_key = os.getenv(env_name)

            if not api_key:
                raise RuntimeError(f"Missing required environment variable: {env_name}")

            connection.execute(
                """
                INSERT INTO api_users (user_id, key_hash)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    key_hash = excluded.key_hash
                """,
                (user_id, hash_api_key(api_key)),
            )


def verify_api_key(
    x_api_key: Annotated[str | None, Header(alias="x-api-key")] = None,
) -> str:
    """Verify the supplied API key using constant-time comparison."""
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is missing",
        )

    supplied_hash = hash_api_key(x_api_key)

    with get_connection() as connection:
        users = connection.execute("SELECT user_id, key_hash FROM api_users").fetchall()

        for user in users:
            if secrets.compare_digest(supplied_hash, user["key_hash"]):
                connection.execute(
                    """
                    UPDATE api_users
                    SET request_count = request_count + 1
                    WHERE user_id = ?
                    """,
                    (user["user_id"],),
                )
                return user["user_id"]

    raise HTTPException(
        status_code=403,
        detail="Invalid API key",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="API Key Authentication Demo",
    lifespan=lifespan,
)


class ChatRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    """Public health endpoint; no API key required."""
    return {"status": "ok"}


@app.post("/chat")
def chat(
    payload: ChatRequest,
    user_id: Annotated[str, Depends(verify_api_key)],
):
    """Protected chat endpoint."""
    return {
        "user_id": user_id,
        "reply": f"Demo response: {payload.message}",
    }


@app.get("/admin/request-counts")
def request_counts(
    user_id: Annotated[str, Depends(verify_api_key)],
):
    """Protected endpoint showing per-user request counts."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT user_id, request_count
            FROM api_users
            ORDER BY user_id
            """
        ).fetchall()

    return {
        "requested_by": user_id,
        "counts": [dict(row) for row in rows],
    }
