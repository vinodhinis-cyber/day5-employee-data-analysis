"""Week 5 Day 4 - Task 2: TestClient testing application."""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="TestClient Demo API")


# Mockable database dependency.
def get_database() -> dict:
    return {"sessions": {"demo": {"session_id": "demo", "user_id": "user1"}}}


# Mockable LLM dependency.
class FakeLLM:
    async def generate(self, message: str) -> str:
        return f"Response: {message}"


def get_llm() -> FakeLLM:
    return FakeLLM()


def verify_api_key(
    x_api_key: Annotated[str | None, Header(alias="x-api-key")] = None,
) -> str:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key is missing")

    if x_api_key != "test-secret-key":
        raise HTTPException(status_code=403, detail="Invalid API key")

    return "user1"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=100)


class ChatResponse(BaseModel):
    reply: str


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "http_error",
            "detail": exc.detail,
        },
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/sessions/{session_id}")
def get_session(
    session_id: str,
    database: Annotated[dict, Depends(get_database)],
    user_id: Annotated[str, Depends(verify_api_key)],
):
    sessions = database["sessions"]

    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    return sessions[session_id]


@app.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    user_id: Annotated[str, Depends(verify_api_key)],
    llm: Annotated[FakeLLM, Depends(get_llm)],
):
    reply = await llm.generate(payload.message)
    return ChatResponse(reply=reply)
