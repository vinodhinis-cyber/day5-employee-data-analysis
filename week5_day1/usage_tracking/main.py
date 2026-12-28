import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from openai import OpenAI
from pydantic import BaseModel
from token_counter import count_tokens
from usage_logger import (
    get_daily_usage,
    initialize_database,
    log_usage,
)

BASE_DIR = Path(__file__).parent

with open(BASE_DIR / "config.json", "r", encoding="utf-8") as file:
    CONFIG = json.load(file)

MODEL = "gpt-4.1-mini"
MODEL_CONFIG = CONFIG["models"][MODEL]
DAILY_BUDGET = CONFIG["daily_budget_usd"]

app = FastAPI(title="Token Usage and Cost Tracker")


class ChatRequest(BaseModel):
    message: str
    use_mock: bool = False


@app.on_event("startup")
def startup():
    initialize_database()


def calculate_cost(prompt_tokens, completion_tokens):
    input_cost = prompt_tokens * MODEL_CONFIG["input_price_per_million"] / 1_000_000

    output_cost = (
        completion_tokens * MODEL_CONFIG["output_price_per_million"] / 1_000_000
    )

    return input_cost + output_cost


@app.post("/chat")
def chat(request: ChatRequest):
    messages = [{"role": "user", "content": request.message}]

    try:
        estimated_tokens = count_tokens(messages, MODEL)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    current_usage = get_daily_usage()

    # Reserve budget for the estimated prompt and maximum output.
    max_output_tokens = 300
    estimated_cost = calculate_cost(
        estimated_tokens,
        max_output_tokens,
    )

    if current_usage["total_cost_usd"] + estimated_cost > DAILY_BUDGET:
        raise HTTPException(
            status_code=429,
            detail="Daily usage budget exceeded.",
        )

    if request.use_mock:
        # Offline test response; these are simulated usage values.
        response_text = "This is a simulated response."
        prompt_tokens = estimated_tokens
        completion_tokens = 8

    else:
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise HTTPException(
                status_code=503,
                detail="OPENAI_API_KEY is not configured.",
            )

        try:
            client = OpenAI(api_key=api_key)

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=max_output_tokens,
            )

            response_text = response.choices[0].message.content or ""

            # Actual token usage reported by the API.
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens

        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail=f"OpenAI API request failed: {error}",
            )

    actual_cost = calculate_cost(
        prompt_tokens,
        completion_tokens,
    )

    log_usage(
        MODEL,
        prompt_tokens,
        completion_tokens,
        actual_cost,
    )

    return {
        "response": response_text,
        "model": MODEL,
        "estimated_prompt_tokens": estimated_tokens,
        "actual_prompt_tokens": prompt_tokens,
        "actual_completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "cost_usd": round(actual_cost, 8),
    }


@app.get("/usage")
def usage():
    daily_usage = get_daily_usage()

    return {
        "date": __import__("datetime").date.today().isoformat(),
        "total_tokens": daily_usage["total_tokens"],
        "total_cost_usd": daily_usage["total_cost_usd"],
        "daily_budget_usd": DAILY_BUDGET,
        "remaining_budget_usd": round(
            max(0, DAILY_BUDGET - daily_usage["total_cost_usd"]),
            8,
        ),
    }
