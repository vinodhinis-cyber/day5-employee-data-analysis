import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
EVALUATION_DIR = Path(__file__).resolve().parent

GOLDEN_FILE = EVALUATION_DIR / "golden_set.json"
RESULTS_FILE = EVALUATION_DIR / "manual_extraction_results.json"


def normalize(skill):
    value = skill.strip().casefold()
    aliases = {
        "rest apis": "rest api",
    }
    return aliases.get(value, value)


def main():
    with GOLDEN_FILE.open(encoding="utf-8") as file:
        golden_set = json.load(file)

    with RESULTS_FILE.open(encoding="utf-8") as file:
        results = json.load(file)

    result_lookup = {item["resume"]: item["extracted_skills"] for item in results}

    tp = fp = fn = 0

    print("MANUAL EXTRACTION EVALUATION")
    print("=" * 45)

    for record in golden_set:
        resume = record["resume"]

        if resume not in result_lookup:
            print(f"{resume}: No manual extraction result")
            continue

        expected = {normalize(skill) for skill in record["expected_skills"]}

        predicted = {normalize(skill) for skill in result_lookup[resume]}

        correct = expected & predicted
        unexpected = predicted - expected
        missing = expected - predicted

        tp += len(correct)
        fp += len(unexpected)
        fn += len(missing)

        print(f"\n{resume} - {record['candidate_name']}")
        print(f"Correct: {sorted(correct)}")
        print(f"Unexpected: {sorted(unexpected)}")
        print(f"Missing: {sorted(missing)}")

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

    print("\n" + "=" * 45)
    print(f"True positives: {tp}")
    print(f"False positives: {fp}")
    print(f"False negatives: {fn}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1-score: {f1:.2%}")
    print(f"Resumes evaluated: {len(result_lookup)}")
    print(f"Golden-set size: {len(golden_set)}")
    print("Evaluation type: Existing manual extraction results")


if __name__ == "__main__":
    main()
