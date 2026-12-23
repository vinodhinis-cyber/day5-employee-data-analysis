import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RESUME_DIR = BASE_DIR / "resumes"
GOLDEN_FILE = Path(__file__).with_name("golden_set.json")


def normalize(skill):
    return skill.strip().casefold()


def evaluate():
    with GOLDEN_FILE.open("r", encoding="utf-8") as file:
        golden_set = json.load(file)

    total_true_positive = 0
    total_false_positive = 0
    total_false_negative = 0

    print("GOLDEN SET SKILL VALIDATION")
    print("=" * 45)

    for record in golden_set:
        resume_path = RESUME_DIR / record["resume"]

        if not resume_path.exists():
            raise FileNotFoundError(resume_path)

        resume_text = resume_path.read_text(encoding="utf-8")

        expected = {normalize(skill) for skill in record["expected_skills"]}

        # For this initial baseline, use the TECHNICAL SKILLS
        # section as the predicted extraction.
        section = resume_text.split("TECHNICAL SKILLS", 1)[1]
        section = section.split("WORK EXPERIENCE", 1)[0]

        predicted = {
            normalize(skill)
            for skill in section.replace("\n", ",").split(",")
            if skill.strip()
        }

        true_positive = len(expected & predicted)
        false_positive = len(predicted - expected)
        false_negative = len(expected - predicted)

        total_true_positive += true_positive
        total_false_positive += false_positive
        total_false_negative += false_negative

        print(f"\n{record['resume']} - {record['candidate_name']}")
        print(f"Correct skills: {true_positive}")
        print(f"Unexpected skills: {false_positive}")
        print(f"Missing skills: {false_negative}")

    precision = (
        total_true_positive / (total_true_positive + total_false_positive)
        if total_true_positive + total_false_positive
        else 0
    )

    recall = (
        total_true_positive / (total_true_positive + total_false_negative)
        if total_true_positive + total_false_negative
        else 0
    )

    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

    print("\n" + "=" * 45)
    print(f"Total correct skills: {total_true_positive}")
    print(f"Total unexpected skills: {total_false_positive}")
    print(f"Total missing skills: {total_false_negative}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall:    {recall:.2%}")
    print(f"F1-score:  {f1:.2%}")


if __name__ == "__main__":
    evaluate()
