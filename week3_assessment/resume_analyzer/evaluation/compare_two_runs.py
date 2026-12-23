import json
from pathlib import Path
from statistics import mean

BASE_DIR = Path(__file__).resolve().parent

RUN_1_FILE = BASE_DIR / "run_1_results.json"
RUN_2_FILE = BASE_DIR / "run_2_results.json"


def load_results(file_path):
    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    if not RUN_1_FILE.exists() or not RUN_2_FILE.exists():
        print("TWO-RUN SCORE COMPARISON")
        print("=" * 40)
        print("Comparison files are not available yet.")
        print("Required files:")
        print("- run_1_results.json")
        print("- run_2_results.json")
        print("Run the model twice and save the actual API results.")
        return

    run_1 = load_results(RUN_1_FILE)
    run_2 = load_results(RUN_2_FILE)

    scores_1 = {item["resume"]: item["score"] for item in run_1}
    scores_2 = {item["resume"]: item["score"] for item in run_2}

    if set(scores_1) != set(scores_2):
        raise ValueError("Both runs must contain the same resumes.")

    differences = [abs(scores_1[resume] - scores_2[resume]) for resume in scores_1]

    print("TWO-RUN SCORE COMPARISON")
    print("=" * 40)

    for resume in scores_1:
        print(
            f"{resume}: Run 1 = {scores_1[resume]:.2f}, "
            f"Run 2 = {scores_2[resume]:.2f}, "
            f"Difference = {abs(scores_1[resume] - scores_2[resume]):.2f}"
        )

    print(f"\nResumes compared: {len(differences)}")
    print(f"Average score difference: {mean(differences):.2f}")


if __name__ == "__main__":
    main()
