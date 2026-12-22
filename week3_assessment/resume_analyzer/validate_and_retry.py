import json
import logging
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationError

logging.basicConfig(
    filename="resume_validation.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


class ResumeData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_name: Optional[str] = None
    skills: list[str] = Field(min_length=1)
    years_of_experience: int = Field(ge=0, le=50)
    education: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)


def simulated_llm_response(attempt, previous_error=None, test="messy"):
    """Simulate an LLM response using predefined outputs."""

    if test == "empty":
        return json.dumps(
            {
                "candidate_name": None,
                "skills": [],
                "years_of_experience": 0,
                "education": [],
            }
        )

    if attempt == 1:
        return json.dumps(
            {
                "candidate_name": "Ravi",
                "skills": ["Python", "SQL"],
                "years_of_experience": 65,
                "education": ["B.Sc Computer Science"],
            }
        )

    if attempt == 2 and previous_error:
        print("Sending validation feedback to simulated LLM...")
        print(previous_error)

        return json.dumps(
            {
                "candidate_name": "Ravi",
                "skills": ["Python", "SQL"],
                "years_of_experience": 5,
                "education": ["B.Sc Computer Science"],
                "strengths": ["Problem solving"],
                "gaps": [],
            }
        )

    return json.dumps(
        {
            "candidate_name": "Ravi",
            "skills": ["Python"],
            "years_of_experience": 5,
        }
    )


def validate_with_retry(test="messy", max_attempts=3):
    previous_error = None
    total_simulated_tokens = 0

    for attempt in range(1, max_attempts + 1):
        print(f"\nAttempt {attempt}")

        output = simulated_llm_response(
            attempt,
            previous_error,
            test,
        )

        # Simulated token count, not actual API usage.
        simulated_tokens = len(output.split())
        total_simulated_tokens += simulated_tokens

        logger.info(
            "Attempt %s | Simulated tokens: %s | Output: %s",
            attempt,
            simulated_tokens,
            output,
        )

        try:
            resume = ResumeData.model_validate_json(output)

            logger.info(
                "Attempt %s succeeded",
                attempt,
            )

            return {
                "success": True,
                "attempts": attempt,
                "data": resume.model_dump(),
                "simulated_tokens": total_simulated_tokens,
            }

        except ValidationError as error:
            previous_error = str(error)

            logger.error(
                "Attempt %s failed | Error: %s",
                attempt,
                previous_error,
            )

            print("Validation failed:")
            print(previous_error)

    return {
        "success": False,
        "attempts": max_attempts,
        "error": "Validation failed after 3 attempts.",
        "simulated_tokens": total_simulated_tokens,
    }


def main():
    print("MESSY RESUME TEST")
    print(validate_with_retry("messy"))

    print("\nEMPTY RESUME TEST")
    print(validate_with_retry("empty"))


if __name__ == "__main__":
    main()
