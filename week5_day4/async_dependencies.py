"""Week 5 Day 4 - Task 1: Async Routes and Dependency Injection."""

from contextlib import asynccontextmanager
from typing import Annotated, Iterator

from fastapi import Depends, FastAPI
from pydantic import BaseModel


# Settings dependency
class Settings:
    app_name: str = "Async LLM Chat API"


class DemoDBSession:
    def __init__(self):
        self.connected = True
        self.closed = False

    def close(self):
        self.closed = True


def get_settings() -> Settings:
    return Settings()


# Fake LLM client for offline demonstration and testing
class FakeLLMClient:
    def __init__(self):
        self.creation_count = 1

    async def generate(self, message: str) -> str:
        return f"Fake LLM response: {message}"


# Create one shared client when the application starts.
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.llm_client = FakeLLMClient()
    yield


app = FastAPI(title="Async LLM Chat API", lifespan=lifespan)


# Shared LLM client dependency
def get_llm_client() -> FakeLLMClient:
    return app.state.llm_client


# Database session dependency
def get_db() -> Iterator[DemoDBSession]:
    db = DemoDBSession()
    try:
        yield db
    finally:
        db.close()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    client_id: int


@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    llm_client: Annotated[FakeLLMClient, Depends(get_llm_client)],
    db: Annotated[dict, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    # Simulated asynchronous I/O call to the LLM.
    reply = await llm_client.generate(request.message)

    return ChatResponse(
        reply=reply,
        client_id=id(llm_client),
    )


@app.get("/")
async def root():
    return {"message": "Async LLM Chat API is running"}
