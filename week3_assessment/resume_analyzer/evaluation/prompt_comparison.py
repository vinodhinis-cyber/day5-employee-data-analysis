import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RESUME_DIR = BASE_DIR / "resumes"
EVALUATION_DIR = Path(__file__).resolve().parent

GOLDEN_FILE = EVALUATION_DIR / "golden_set.json"
ORIGINAL_PROMPT = BASE_DIR / "analyzer_api" / "main.py"
IMPROVED_PROMPT = EVALUATION_DIR / "extraction_prompt_v2.txt"


def load_golden_set():
    with GOLDEN_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    records = load_golden_set()

    print("PROMPT COMPARISON PREPARATION")
    print("=" * 45)
    print(f"Golden-set resumes: {len(records)}")
    print(f"Original prompt source: {ORIGINAL_PROMPT}")
    print(f"Improved prompt exists: {IMPROVED_PROMPT.exists()}")

    for record in records:
        resume_path = RESUME_DIR / record["resume"]

        if not resume_path.exists():
            raise FileNotFoundError(resume_path)

        print(
            f"{record['resume']}: " f"{len(record['expected_skills'])} expected skills"
        )

    print("\nPreparation successful.")
    print("Live LLM comparison requires available OpenAI API credits.")
    print("No simulated results are reported as real LLM results.")


if __name__ == "__main__":
    main()
