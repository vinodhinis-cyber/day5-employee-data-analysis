"""Week 5 Day 3 - Task 2: FastAPI Routes and Pydantic Models."""

from uuid import uuid4

from fastapi import FastAPI, Path, Request
from pydantic import BaseModel, Field

app = FastAPI(title="Chat API", version="1.0.0")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    session_id: str
    message: str
    reply: str


# Bonus: Add X-Request-ID to every response.
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


# GET route with a path parameter.
@app.get("/sessions/{session_id}")
async def get_session(
    session_id: str = Path(min_length=1, max_length=100),
):
    return {
        "session_id": session_id,
        "status": "active",
        "message": "Session retrieved successfully",
    }


# POST route with a Pydantic request body.
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # model_validate() validates the input and creates a model instance.
    validated_request = ChatRequest.model_validate({"message": request.message})

    # model_dump() converts the model into a Python dictionary.
    request_data = validated_request.model_dump()

    return ChatResponse(
        session_id=str(uuid4()),
        message=request_data["message"],
        reply=f"You said: {request_data['message']}",
    )


@app.get("/")
async def root():
    return {"message": "Chat API is running"}
