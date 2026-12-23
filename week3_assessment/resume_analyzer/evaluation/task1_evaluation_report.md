# Week 4 – Day 5 – Task 1 Evaluation Report

## 1. API Testing

- Total tests: 13
- Passed: 13
- Failed: 0
- Code coverage: 77%
- Testing framework: pytest with FastAPI TestClient and mocked OpenAI responses.

## 2. Golden Set Evaluation

- Total resumes: 8
- Expected skills: 39
- Correct skills: 39
- Unexpected skills: 0
- Missing skills: 0

Rule-based baseline results:
- Precision: 100%
- Recall: 100%
- F1-score: 100%

Note: These results represent offline rule-based skill validation, not live LLM extraction performance.

## 3. Manual Extraction Evaluation

Three resumes had existing manual extraction results.

- True positives: 14
- False positives: 1
- False negatives: 0
- Precision: 93.33%
- Recall: 100%
- F1-score: 96.55%

Only 3 of the 8 resumes were included in this manual evaluation.

## 4. Improved Prompt

- Created `extraction_prompt_v2.txt`.
- Connected the improved prompt to the Resume Analyzer API.
- Added an automated test verifying that the improved prompt is loaded.
- The prompt includes evidence-based skill matching and instructions against inventing skills.

## 5. Two-Run Score Comparison

Created `compare_two_runs.py` to calculate the absolute score difference between two actual API runs.

The comparison has not been performed because the OpenAI API account currently has $0.00 in available credits.

## 6. Prompt Improvement Comparison

The improved prompt is connected and tested through mocked API tests.

A live comparison between the original and improved prompts has not been performed because API credits are unavailable. No simulated results are presented as actual model results.

## 7. Limitations

- Live LLM evaluation could not be completed due to unavailable API credits.
- Average score difference across two actual model runs is pending.
- Measured improvement between the original and improved prompts is pending.
- Manual extraction results currently cover only three resumes.

## 8. Conclusion

The API tests, offline golden-set validation, manual evaluation, improved prompt integration, and code coverage checks have been completed.

Live LLM performance evaluation and prompt comparison remain pending due to API billing limitations.