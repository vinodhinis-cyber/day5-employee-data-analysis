import asyncio
import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse

app = FastAPI(title="Streaming Chat API")


async def generate_response(request: Request):
    words = [
        "Hello! ",
        "This ",
        "is ",
        "a ",
        "streaming ",
        "response ",
        "from ",
        "FastAPI. ",
        "Each ",
        "chunk ",
        "appears ",
        "gradually.",
    ]

    try:
        for word in words:
            if await request.is_disconnected():
                print("Client disconnected.")
                return

            event_data = json.dumps({"text": word})
            yield f"data: {event_data}\n\n"

            await asyncio.sleep(0.5)

        if not await request.is_disconnected():
            yield "data: [DONE]\n\n"

    except asyncio.CancelledError:
        print("Streaming task cancelled.")
        raise


@app.post("/chat/stream")
async def chat_stream(request: Request):
    return StreamingResponse(
        generate_response(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/")
async def home():
    return {"message": "FastAPI Streaming API is running"}


@app.get("/demo", response_class=HTMLResponse)
async def demo():
    html_file = Path(__file__).with_name("demo.html")
    return html_file.read_text(encoding="utf-8")
