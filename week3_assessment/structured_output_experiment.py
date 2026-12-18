import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError

# Load API key
load_dotenv("week3_assessment/.env")
client = OpenAI()

MODEL = "gpt-4.1-mini"


# Expected output structure
class Resume(BaseModel):
    name: str
    skills: list[str]
    years_experience: int


# Read five resumes
resume_file = Path("week3_assessment/prompts/resumes.txt")
resume_text = resume_file.read_text(encoding="utf-8")

resume_paragraphs = [item.strip() for item in resume_text.split("\n\n") if item.strip()]

if len(resume_paragraphs) != 5:
    raise ValueError(f"Expected 5 resumes, found {len(resume_paragraphs)}")


plain_invalid = 0
json_mode_invalid = 0


def validate_output(output, experiment, number):
    try:
        parsed = json.loads(output)
        Resume.model_validate(parsed)
        print(f"{experiment} - Resume {number}: Valid")
        return True

    except (json.JSONDecodeError, ValidationError) as error:
        print(f"{experiment} - Resume {number}: Invalid")
        print(error)
        return False


for number, resume in enumerate(resume_paragraphs, start=1):

    prompt = f"""
    Extract the name, skills, and years_experience
    from this resume:

    {resume}

    Return JSON only with these fields:
    name, skills, years_experience.
    """

    # Experiment 1: Plain prompting
    try:
        plain_response = client.chat.completions.create(
            model=MODEL, messages=[{"role": "user", "content": prompt}], temperature=0
        )

        plain_output = plain_response.choices[0].message.content or ""

        if not validate_output(plain_output, "Plain", number):
            plain_invalid += 1

    except Exception as error:
        print("Plain experiment failed:", error)
        raise

    # Experiment 2: JSON mode
    try:
        json_response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                    + "\nReturn a JSON object. Use an array for skills "
                    + "and an integer for years_experience.",
                }
            ],
            response_format={"type": "json_object"},
            temperature=0,
        )

        json_output = json_response.choices[0].message.content or ""

        if not validate_output(json_output, "JSON mode", number):
            json_mode_invalid += 1

    except Exception as error:
        print("JSON mode experiment failed:", error)
        raise


print("\n========== FINAL RESULTS ==========")
print(f"Plain prompting invalid JSON: {plain_invalid}/5")
print(f"JSON mode invalid JSON: {json_mode_invalid}/5")
