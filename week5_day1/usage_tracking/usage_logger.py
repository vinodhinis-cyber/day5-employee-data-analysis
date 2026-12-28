import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "usage.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS api_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL,
                completion_tokens INTEGER NOT NULL,
                total_tokens INTEGER NOT NULL,
                cost_usd REAL NOT NULL
            )
        """
        )


def log_usage(model, prompt_tokens, completion_tokens, cost_usd):
    timestamp = datetime.now().astimezone().isoformat()
    total_tokens = prompt_tokens + completion_tokens

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO api_usage (
                timestamp, model, prompt_tokens,
                completion_tokens, total_tokens, cost_usd
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                model,
                prompt_tokens,
                completion_tokens,
                total_tokens,
                cost_usd,
            ),
        )


def get_daily_usage():
    today = datetime.now().astimezone().date().isoformat()

    with get_connection() as connection:
        result = connection.execute(
            """
            SELECT
                COALESCE(SUM(total_tokens), 0),
                COALESCE(SUM(cost_usd), 0)
            FROM api_usage
            WHERE date(timestamp) = ?
            """,
            (today,),
        ).fetchone()

    return {
        "total_tokens": result[0],
        "total_cost_usd": round(result[1], 8),
    }
