import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RESUME_DIR = BASE_DIR / "resumes"
RESULT_DIR = BASE_DIR / "keyword_matching_results"
JOB_DIR = BASE_DIR / "job_description"
JOBS = {
    "Python Developer": {
        "file": "python_developer.txt",
        "skills": ["Python", "Django", "REST API", "SQL", "Git"],
        "experience": 2,
        "experience_type": "software development",
        "education": ["Computer Science", "Information Technology"],
    },
    "Data Analyst": {
        "file": "data_analyst.txt",
        "skills": ["Python", "SQL", "Excel", "Power BI", "Tableau"],
        "experience": 2,
        "experience_type": "data analysis",
        "education": [
            "Statistics",
            "Data Science",
            "Computer Science",
            "Information Technology",
        ],
    },
}


def normalize(text):
    return re.sub(r"[^a-z0-9+# ]", " ", text.lower())


def contains_term(text, term):
    pattern = r"(?<![a-z0-9+#])" + re.escape(term.lower()) + r"(?![a-z0-9+#])"
    return re.search(pattern, text) is not None


def read_text_resume(path):
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")

    import pymupdf

    with pymupdf.open(path) as document:
        return "\n".join(page.get_text() for page in document)


def extract_experience(text):
    match = re.search(
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+experience",
        text,
        re.IGNORECASE,
    )
    return float(match.group(1)) if match else 0


def score_resume(text, job):
    normalized = normalize(text)

    matched = [skill for skill in job["skills"] if contains_term(normalized, skill)]
    missing = [skill for skill in job["skills"] if skill not in matched]

    # Required skills: 70 points.
    skill_score = (len(matched) / len(job["skills"])) * 70

    # Experience: 20 points.
    years = extract_experience(text)
    experience_score = min(years / job["experience"], 1) * 20

    # Education: 10 points.
    education_score = (
        10 if any(contains_term(normalized, term) for term in job["education"]) else 0
    )

    total = round(skill_score + experience_score + education_score, 2)

    return {
        "score": total,
        "matched_skills": matched,
        "missing_skills": missing,
        "experience_years": years,
        "skill_score": round(skill_score, 2),
        "experience_score": round(experience_score, 2),
        "education_score": education_score,
        "reasoning": (
            f"Matched {len(matched)} of {len(job['skills'])} required skills. "
            f"Resume indicates {years:g} years of experience. "
            f"Education match: {'yes' if education_score else 'not identified'}."
        ),
    }


def main():
    RESULT_DIR.mkdir(exist_ok=True)

    resume_files = sorted(
        path for path in RESUME_DIR.iterdir() if path.suffix.lower() in {".txt", ".pdf"}
    )

    all_results = {}

    for job_name, job in JOBS.items():
        job_file = JOB_DIR / job["file"]

        if not job_file.exists():
            raise FileNotFoundError(f"Missing job description: {job_file}")

        results = []

        for resume_path in resume_files:
            try:
                text = read_text_resume(resume_path)

                if not text.strip():
                    print(f"Pending OCR: {resume_path.name}")
                    continue

                result = score_resume(text, job)
                result["resume_file"] = resume_path.name
                result["candidate_name"] = (
                    re.search(r"(?im)^Name:\s*(.+)$", text).group(1).strip()
                    if re.search(r"(?im)^Name:\s*(.+)$", text)
                    else "Unknown"
                )
                results.append(result)

            except Exception as error:
                print(f"Could not process {resume_path.name}: {error}")

        results.sort(key=lambda item: item["score"], reverse=True)
        all_results[job_name] = results

        print(f"\n{'=' * 60}")
        print(f"{job_name} - KEYWORD MATCHING RANKING")
        print("=" * 60)

        for rank, item in enumerate(results, start=1):
            print(
                f"{rank}. {item['candidate_name']} "
                f"({item['resume_file']}) - {item['score']}/100"
            )
            print(f"   Matched: {', '.join(item['matched_skills'])}")
            print(f"   Missing: {', '.join(item['missing_skills'])}")

    output_file = RESULT_DIR / "keyword_matching_results.json"
    output_file.write_text(
        json.dumps(all_results, indent=4),
        encoding="utf-8",
    )

    print(f"\nResults saved to: {output_file}")
    print("Note: These are deterministic keyword scores, not LLM scores.")


if __name__ == "__main__":
    main()
