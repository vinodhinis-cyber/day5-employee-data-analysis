import re
from pathlib import Path

import pymupdf
import tiktoken


def clean_text(text):
    """Remove extra spaces, blank lines, and page-number lines."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"(?im)^\s*page\s+\d+(\s+of\s+\d+)?\s*$", "", text)
    text = re.sub(r"(?m)^\s*\d+\s*$", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def read_resume(path):
    """Read a PDF or TXT resume and return cleaned text."""
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() == ".pdf":
        text_parts = []

        with pymupdf.open(path) as document:
            for page in document:
                text_parts.append(page.get_text())

        text = "\n".join(text_parts)

    elif path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8")

    else:
        raise ValueError("Unsupported file type. Use PDF or TXT.")

    cleaned = clean_text(text)

    if not cleaned:
        raise ValueError(
            "No text found. The PDF may be scanned or the file may be empty."
        )

    return cleaned


def count_tokens(text):
    """Count tokens using the cl100k_base encoding."""
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


if __name__ == "__main__":
    resume_folder = Path(__file__).parent / "resumes"

    for resume_path in sorted(resume_folder.iterdir()):
        if resume_path.suffix.lower() not in {".pdf", ".txt"}:
            continue

        try:
            resume_text = read_resume(resume_path)
            characters = len(resume_text)
            tokens = count_tokens(resume_text)

            print(f"{resume_path.name}: " f"{characters} characters, {tokens} tokens")

        except (ValueError, FileNotFoundError) as error:
            print(f"{resume_path.name}: Error - {error}")
