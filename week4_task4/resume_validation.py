import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

BASE_DIR = Path(__file__).resolve().parent


class Resume(BaseModel):
    name: str = Field(min_length=1)
    skills: list[str]
    years_experience: int = Field(ge=0)


def main():
    input_file = BASE_DIR / "golden_resumes.json"

    with open(input_file, encoding="utf-8") as file:
        resumes = json.load(file)

    valid_count = 0
    invalid_count = 0
    results = []

    for item in resumes:
        try:
            # Validate the expected JSON record.
            expected = item["expected"]
            resume = Resume.model_validate(expected)

            valid_count += 1

            results.append(
                {"name": resume.name, "valid": True, "data": resume.model_dump()}
            )

            print(f"{resume.name}: VALID")

        except (ValidationError, KeyError, TypeError) as error:
            invalid_count += 1

            results.append({"valid": False, "error": str(error)})

            print(f"Invalid record: {error}")

    print("\nRESUME VALIDATION SUMMARY")
    print("------------------------")
    print(f"Total records: {len(resumes)}")
    print(f"Valid records: {valid_count}")
    print(f"Invalid records: {invalid_count}")

    output_file = BASE_DIR / "resume_validation_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
