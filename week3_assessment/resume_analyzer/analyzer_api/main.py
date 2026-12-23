import json
import logging
import os
import re
import time
import uuid
from pathlib import Path

import pymupdf
import tiktoken
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    OpenAI,
    RateLimitError,
)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
load_dotenv(PROJECT_DIR.parent / ".env")

app = FastAPI(
    title="Resume Analyzer API",
    description="Analyze resumes against job descriptions.",
    version="2.0.0",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("resume_analyzer")

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_RESUME_TOKENS = 12000
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MODEL = "gpt-4.1-mini"
LLM_TIMEOUT = 20
MAX_RETRIES = 2


def clean_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def count_tokens(text: str) -> int:
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


def read_resume_bytes(content: bytes, extension: str) -> str:
    if extension == ".txt":
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(400, "The TXT file must use UTF-8 encoding.")

    elif extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise HTTPException(400, "Invalid PDF file.")

        try:
            with pymupdf.open(stream=content, filetype="pdf") as document:
                text = "\n".join(page.get_text() for page in document)
        except Exception:
            raise HTTPException(400, "The uploaded PDF could not be read.")
    else:
        raise HTTPException(415, "Only PDF and TXT files are supported.")

    text = clean_text(text)

    if not text:
        raise HTTPException(422, "No readable text found. Scanned PDFs require OCR.")

    return text


def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    input_rate = float(os.getenv("MODEL_INPUT_COST_PER_MILLION", "0"))
    output_rate = float(os.getenv("MODEL_OUTPUT_COST_PER_MILLION", "0"))

    return round(
        (input_tokens * input_rate + output_tokens * output_rate) / 1_000_000,
        8,
    )


def validate_result(content: str) -> dict:
    result = json.loads(content)

    required = {
        "candidate_name",
        "matched_skills",
        "missing_skills",
        "reasoning",
    }

    if not isinstance(result, dict) or set(result) != required:
        raise ValueError("Invalid response fields.")

    if not isinstance(result["candidate_name"], str):
        raise ValueError("Invalid candidate name.")

    for field in ("matched_skills", "missing_skills"):
        if not isinstance(result[field], list):
            raise ValueError("Invalid skill list.")
        if not all(isinstance(item, str) for item in result[field]):
            raise ValueError("Invalid skill values.")

    if not isinstance(result["reasoning"], str):
        raise ValueError("Invalid reasoning.")

    return result


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    logger.info(
        "Request started id=%s method=%s path=%s",
        request_id,
        request.method,
        request.url.path,
    )

    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed id=%s status=%s",
            request_id,
            response.status_code,
        )

        return response

    except Exception:
        logger.exception("Request failed id=%s", request_id)
        raise


@app.get("/health")
def health():
    return {"status": "ok", "service": "resume-analyzer"}


@app.post("/analyze")
async def analyze(
    request: Request,
    job_description: str = Form(...),
    resume_text: str | None = Form(None),
    resume_file: UploadFile | None = File(None),
):
    has_text = bool(resume_text and resume_text.strip())
    has_file = resume_file is not None

    if has_text == has_file:
        raise HTTPException(
            400, "Provide exactly one resume input: resume_text or resume_file."
        )

    if not job_description.strip():
        raise HTTPException(400, "Job description cannot be empty.")

    if resume_file:
        extension = Path(resume_file.filename or "").suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(415, "Only PDF and TXT files are supported.")

        content = await resume_file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(413, "Resume file exceeds the 5 MB limit.")

        resume = read_resume_bytes(content, extension)
    else:
        resume = clean_text(resume_text or "")

        if not resume:
            raise HTTPException(400, "Resume text cannot be empty.")

    resume_tokens = count_tokens(resume)

    if resume_tokens > MAX_RESUME_TOKENS:
        raise HTTPException(
            413,
            f"Resume exceeds the {MAX_RESUME_TOKENS}-token limit.",
        )

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            503, "OpenAI API key is not configured. Check week3_assessment/.env."
        )
    prompt_path = PROJECT_DIR / "evaluation" / "extraction_prompt_v2.txt"

    try:
        prompt = prompt_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise HTTPException(
            500,
            "Improved extraction prompt file was not found.",
        )

    client = OpenAI(
        api_key=api_key,
        timeout=LLM_TIMEOUT,
        max_retries=0,
    )

    result = None
    response = None
    last_error = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": prompt},
                    {
                        "role": "user",
                        "content": (
                            f"JOB DESCRIPTION:\n{job_description}\n\n"
                            f"RESUME:\n{resume}"
                        ),
                    },
                ],
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError("Empty AI response.")

            result = validate_result(content)
            break

        except (APITimeoutError, APIConnectionError) as error:
            last_error = error
            logger.warning("LLM connection/timeout error attempt=%s", attempt + 1)

        except RateLimitError as error:
            error_message = str(error).lower()

            if "insufficient_quota" in error_message:
                raise HTTPException(
                    503,
                    "OpenAI API quota exhausted. Please check your API credits.",
                )

            last_error = error
            logger.warning("LLM rate limit attempt=%s", attempt + 1)

        except (ValueError, TypeError, AttributeError, json.JSONDecodeError) as error:
            last_error = error
            logger.warning("Invalid LLM JSON attempt=%s", attempt + 1)

        except APIStatusError as error:
            logger.error("LLM API status error: %s", error.status_code)
            raise HTTPException(503, "The AI service is temporarily unavailable.")

        if attempt < MAX_RETRIES:
            time.sleep(1)

    if result is None:
        if isinstance(last_error, (APITimeoutError, APIConnectionError)):
            raise HTTPException(
                503, "The AI service timed out or is unavailable. Please try again."
            )

        if isinstance(last_error, RateLimitError):
            raise HTTPException(503, "The AI service is busy. Please try again later.")

        raise HTTPException(
            502, "The AI returned invalid JSON after multiple attempts."
        )

    matched = result["matched_skills"]
    missing = result["missing_skills"]
    total_skills = len(matched) + len(missing)

    score = round(len(matched) / total_skills * 100, 2) if total_skills else 0

    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0

    return {
        "candidate_name": result["candidate_name"],
        "score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "reasoning": result["reasoning"],
        "score_type": "matched_skills_percentage",
        "token_usage": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
        },
        "estimated_cost_usd": estimate_cost(input_tokens, output_tokens),
        "model": MODEL,
        "request_id": request.state.request_id,
    }
