import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
RESULTS_DIR = BASE_DIR / "manual_results"
SCHEMA_FILE = BASE_DIR / "extraction_schema.json"

with SCHEMA_FILE.open(encoding="utf-8") as file:
    schema = json.load(file)

required_fields = set(schema["required"])

success = 0
errors = 0

for number in range(1, 4):
    file_path = RESULTS_DIR / f"resume_0{number}.json"

    try:
        with file_path.open(encoding="utf-8") as file:
            data = json.load(file)

        if set(data.keys()) != required_fields:
            raise ValueError("Required fields do not match the schema.")

        for field in ["skills", "education", "strengths", "gaps"]:
            if not isinstance(data[field], list):
                raise ValueError(f"{field} must be a list.")

        if data["candidate_name"] is not None and not isinstance(
            data["candidate_name"], str
        ):
            raise ValueError("Invalid candidate_name.")

        years = data["years_of_experience"]
        if years is not None and not isinstance(years, (int, float)):
            raise ValueError("Invalid years_of_experience.")

        for item in data["skill_evidence"]:
            if set(item.keys()) != {"skill", "evidence"}:
                raise ValueError("Invalid skill_evidence structure.")

        print(f"{file_path.name}: Valid JSON and schema structure")
        success += 1

    except (json.JSONDecodeError, ValueError, TypeError) as error:
        print(f"{file_path.name}: Error - {error}")
        errors += 1

print("\nMANUAL JSON VALIDATION SUMMARY")
print(f"Valid files: {success}/3")
print(f"Invalid files: {errors}/3")
