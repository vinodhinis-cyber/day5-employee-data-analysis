"""Week 5 Day 4 - Task 2: Errors and CORS."""

from contextlib import asynccontextmanager
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class FakeLLMClient:
    """Offline LLM client for demonstration."""

    async def generate(self, message: str) -> str:
        if message == "upstream-fail":
            raise RuntimeError("Simulated upstream LLM failure")
        return f"Fake LLM response: {message}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.llm_client = FakeLLMClient()
    app.state.sessions = {"demo": {"session_id": "demo"}}
    yield


app = FastAPI(title="Errors and CORS API", lifespan=lifespan)

# Allow only the two approved frontend origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_llm_client() -> FakeLLMClient:
    return app.state.llm_client


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid4())[:4])
    request.state.request_id = request_id

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    error_names = {
        404: "not_found",
        413: "payload_too_large",
        502: "upstream_error",
    }

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": error_names.get(exc.status_code, "http_error"),
            "detail": exc.detail,
            "request_id": getattr(request.state, "request_id", "unknown"),
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": "An unexpected error occurred",
            "request_id": getattr(request.state, "request_id", "unknown"),
        },
    )


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    reply: str


@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    sessions = app.state.sessions

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return sessions[session_id]


@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    llm_client: Annotated[FakeLLMClient, Depends(get_llm_client)],
):
    if len(request.message) > 100:
        raise HTTPException(
            status_code=413,
            detail="Message is too long",
        )

    try:
        reply = await llm_client.generate(request.message)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Upstream LLM service failed",
        ) from exc

    return ChatResponse(reply=reply)


@app.get("/")
async def root():
    return {"message": "Errors and CORS API is running"}
