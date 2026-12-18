import json
from pathlib import Path

from pydantic import BaseModel, ValidationError


# Define the expected JSON structure
class Resume(BaseModel):
    name: str
    skills: list[str]
    years_experience: int


# Read resume paragraphs
resume_file = Path("week3_assessment/prompts/resumes.txt")
resume_text = resume_file.read_text(encoding="utf-8")

resume_paragraphs = [item.strip() for item in resume_text.split("\n\n") if item.strip()]


# Sample structured outputs for local validation
sample_outputs = [
    {
        "name": "Ravi Kumar",
        "skills": ["Python", "Django", "SQL", "REST APIs"],
        "years_experience": 3,
    },
    {
        "name": "Priya Sharma",
        "skills": ["Excel", "Python", "SQL", "Power BI", "Tableau"],
        "years_experience": 5,
    },
    {
        "name": "Arun Kumar",
        "skills": ["Java", "Spring Boot", "MySQL", "Git"],
        "years_experience": 2,
    },
    {
        "name": "Meena Raj",
        "skills": ["Python", "TensorFlow", "Scikit-learn", "NLP"],
        "years_experience": 4,
    },
    {
        "name": "Karthik S",
        "skills": ["HTML", "CSS", "JavaScript", "React"],
        "years_experience": 1,
    },
]


valid_count = 0

for index, output in enumerate(sample_outputs, start=1):
    try:
        json_output = json.dumps(output)
        parsed_data = json.loads(json_output)
        resume = Resume.model_validate(parsed_data)

        valid_count += 1
        print(f"Resume {index}: Valid")
        print(resume)

    except (json.JSONDecodeError, ValidationError) as error:
        print(f"Resume {index}: Invalid")
        print(error)


print(f"\nValid resumes: {valid_count}/5")
