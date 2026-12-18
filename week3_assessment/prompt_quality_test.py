from pathlib import Path

prompt_file = Path("week3_assessment/prompts/bad_prompts.txt")
content = prompt_file.read_text(encoding="utf-8")

improved_prompts = [
    (
        "Extract the candidate's name, technical skills, and years of "
        "experience. Return only a JSON object with the fields name, "
        "skills, and years_experience."
    ),
    (
        "Extract the candidate's name, skills, and years of experience. "
        "Return valid JSON with name as a string, skills as an array "
        "of strings, and years_experience as an integer."
    ),
    """Extract the resume details using this JSON structure:
    {"name": "string", "skills": ["string"], "years_experience": 0}.
    Use the actual information from the supplied resume.""",
    """Return only one valid JSON object containing:
    name, skills, and years_experience.
    Do not include explanations, Markdown, or additional text.""",
]

required_fields = ["name", "skills", "years_experience"]

print("PROMPT IMPROVEMENT CHECK\n")

for index, prompt in enumerate(improved_prompts, start=1):
    has_fields = all(field in prompt for field in required_fields)
    has_json = "json" in prompt.lower()

    print(f"Improved Prompt {index}")
    print("Required fields:", "Present" if has_fields else "Missing")
    print("JSON instruction:", "Present" if has_json else "Missing")

    if has_fields and has_json:
        print("Quality check: Passed")
    else:
        print("Quality check: Needs improvement")

    print()

print("All four improved prompts were reviewed.")
