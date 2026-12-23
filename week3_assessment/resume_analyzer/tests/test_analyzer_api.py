import json
from types import SimpleNamespace

from fastapi.testclient import TestClient

from week3_assessment.resume_analyzer.analyzer_api import main

client = TestClient(main.app)


def make_response(content):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(
            prompt_tokens=100,
            completion_tokens=50,
        ),
    )


class MockOpenAI:
    def __init__(self, responses):
        self.responses = responses
        self.call_count = 0
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        response = self.responses[self.call_count]
        self.call_count += 1

        if isinstance(response, Exception):
            raise response

        return response


VALID_RESULT = json.dumps(
    {
        "candidate_name": "Test Candidate",
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["FastAPI"],
        "reasoning": "The candidate has Python and SQL experience.",
    }
)


def test_successful_resume_analysis(monkeypatch):
    mock_client = MockOpenAI([make_response(VALID_RESULT)])

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "OpenAI", lambda **kwargs: mock_client)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer with SQL skills",
            "resume_text": "Test Candidate has Python and SQL experience.",
        },
    )

    assert response.status_code == 200
    assert response.json()["candidate_name"] == "Test Candidate"
    assert response.json()["matched_skills"] == ["Python", "SQL"]
    assert response.json()["score"] == 66.67
    assert "X-Request-ID" in response.headers
    assert mock_client.call_count == 1


def test_invalid_json_then_success(monkeypatch):
    mock_client = MockOpenAI(
        [
            make_response("This is not valid JSON"),
            make_response(VALID_RESULT),
        ]
    )

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "OpenAI", lambda **kwargs: mock_client)
    monkeypatch.setattr(main.time, "sleep", lambda seconds: None)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Test Candidate knows Python and SQL.",
        },
    )

    assert response.status_code == 200
    assert response.json()["candidate_name"] == "Test Candidate"
    assert mock_client.call_count == 2


def test_empty_resume_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 422
    assert "No readable text found" in response.json()["detail"]


def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "resume.docx",
                b"Test resume",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 415
    assert response.json()["detail"] == ("Only PDF and TXT files are supported.")


def test_empty_job_description():
    response = client.post(
        "/analyze",
        data={
            "job_description": "   ",
            "resume_text": "Python developer",
        },
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Job description cannot be empty."


def test_missing_resume_input():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
    )
    assert response.status_code == 400
    assert "Provide exactly one resume input" in response.json()["detail"]


def test_both_resume_inputs_rejected():
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Python developer",
        },
        files={"resume_file": ("resume.txt", b"Python developer", "text/plain")},
    )
    assert response.status_code == 400


def test_invalid_pdf_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={"resume_file": ("resume.pdf", b"not a pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file."


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Python developer",
        },
    )
    assert response.status_code == 503
    assert "API key is not configured" in response.json()["detail"]


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "resume-analyzer",
    }


def test_resume_text_exceeds_token_limit(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "count_tokens", lambda text: 12001)

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Python developer",
        },
    )

    assert response.status_code == 413
    assert "token limit" in response.json()["detail"]


def test_resume_file_exceeds_size_limit():
    large_content = b"a" * (main.MAX_FILE_SIZE + 1)

    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "large_resume.txt",
                large_content,
                "text/plain",
            )
        },
    )

    assert response.status_code == 413
    assert "5 MB limit" in response.json()["detail"]


def test_improved_prompt_is_loaded(monkeypatch):
    mock_client = MockOpenAI([make_response(VALID_RESULT)])

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "OpenAI", lambda **kwargs: mock_client)

    captured = {}

    def capture_create(**kwargs):
        captured["messages"] = kwargs["messages"]
        return make_response(VALID_RESULT)

    mock_client.chat.completions.create = capture_create

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Test Candidate has Python and SQL experience.",
        },
    )

    assert response.status_code == 200

    system_prompt = captured["messages"][0]["content"]

    assert "Do not infer skills from job titles alone." in system_prompt
    assert "Do not invent qualifications" in system_prompt
