import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent / ".env")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

PROMPT_FILES = {
    "v1": "classification_v1.txt",
    "v2": "classification_v2.txt",
    "v3": "classification_v3.txt",
}

MODEL = "gpt-4.1-mini"


def load_json(filename):
    with open(BASE_DIR / filename, encoding="utf-8") as file:
        return json.load(file)


def classify_ticket(prompt_template, ticket_text):
    prompt = prompt_template.replace("{ticket}", ticket_text)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )

    return json.loads(response.choices[0].message.content)


def main():
    tickets = load_json("golden_tickets.json")
    results = {}

    for version, filename in PROMPT_FILES.items():
        prompt_template = (BASE_DIR / filename).read_text(encoding="utf-8")

        correct = 0
        predictions = []

        print(f"\nEvaluating {version.upper()}")

        for ticket in tickets:
            try:
                prediction = classify_ticket(prompt_template, ticket["text"])

                category_correct = prediction.get("category") == ticket["category"]
                priority_correct = prediction.get("priority") == ticket["priority"]

                is_correct = category_correct and priority_correct

                if is_correct:
                    correct += 1

                predictions.append(
                    {
                        "id": ticket["id"],
                        "expected_category": ticket["category"],
                        "expected_priority": ticket["priority"],
                        "predicted_category": prediction.get("category"),
                        "predicted_priority": prediction.get("priority"),
                        "correct": is_correct,
                    }
                )

                print(
                    f"Ticket {ticket['id']}: "
                    f"{'CORRECT' if is_correct else 'INCORRECT'}"
                )

            except Exception as error:
                print(f"Ticket {ticket['id']} failed: {error}")
                predictions.append(
                    {
                        "id": ticket["id"],
                        "correct": False,
                        "error": str(error),
                    }
                )

        accuracy = correct / len(tickets) * 100

        results[version] = {
            "correct": correct,
            "total": len(tickets),
            "accuracy_percent": round(accuracy, 2),
            "predictions": predictions,
        }

        print(f"{version.upper()} accuracy: {correct}/{len(tickets)}")
        print(f"Accuracy: {accuracy:.2f}%")

    output_file = BASE_DIR / "classification_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
