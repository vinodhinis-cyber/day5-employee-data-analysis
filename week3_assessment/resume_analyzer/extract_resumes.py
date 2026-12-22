import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from resume_input import read_resume

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
OUTPUT_DIR = BASE_DIR / "extraction_results"
PROMPT_FILE = BASE_DIR / "extraction_prompt_v1.txt"

load_dotenv(BASE_DIR.parent / ".env")

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found in week3_assessment/.env")

client = OpenAI(api_key=api_key)

REQUIRED_FIELDS = {
    "candidate_name",
    "skills",
    "years_of_experience",
    "education",
    "strengths",
    "gaps",
    "skill_evidence",
}


def validate_result(data):
    """Check required fields and their basic data types."""
    if not isinstance(data, dict):
        return False

    if set(data.keys()) != REQUIRED_FIELDS:
        return False

    if data["candidate_name"] is not None and not isinstance(
        data["candidate_name"], str
    ):
        return False

    years = data["years_of_experience"]
    if years is not None and (
        not isinstance(years, (int, float)) or isinstance(years, bool)
    ):
        return False

    for field in ["skills", "education", "strengths", "gaps"]:
        if not isinstance(data[field], list):
            return False
        if not all(isinstance(item, str) for item in data[field]):
            return False

    if not isinstance(data["skill_evidence"], list):
        return False

    for item in data["skill_evidence"]:
        if not isinstance(item, dict):
            return False
        if set(item.keys()) != {"skill", "evidence"}:
            return False
        if not all(isinstance(item[field], str) for field in ["skill", "evidence"]):
            return False

    return True


def extract_resume(resume_path, system_prompt):
    """Send one resume to the model and return its JSON extraction."""
    resume_text = read_resume(resume_path)

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Extract information from this resume:\n\n{resume_text}",
            },
        ],
    )

    result_text = response.choices[0].message.content
    result = json.loads(result_text)

    if not validate_result(result):
        raise ValueError("Model output does not match the required fields.")

    return result


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    system_prompt = PROMPT_FILE.read_text(encoding="utf-8")

    resume_files = sorted(
        path for path in RESUME_DIR.iterdir() if path.suffix.lower() in {".txt", ".pdf"}
    )

    successful = 0

    for resume_path in resume_files:
        print(f"\nProcessing: {resume_path.name}")

        try:
            result = extract_resume(resume_path, system_prompt)

            output_file = OUTPUT_DIR / f"{resume_path.stem}.json"
            output_file.write_text(
                json.dumps(result, indent=4, ensure_ascii=False),
                encoding="utf-8",
            )

            successful += 1
            print(f"Extraction successful: {output_file.name}")

        except Exception as error:
            print(f"Extraction failed: {error}")

            if "429" in str(error) or "insufficient_quota" in str(error):
                print("API quota exhausted. Stopping further API calls.")
                break

    print(f"\nSuccessful extractions: {successful}/{len(resume_files)}")


if __name__ == "__main__":
    main()
