# Week 4 Task 4 — Prompt Engineering Toolkit

## 1. Objective

Explore prompt engineering techniques, including:
- System prompts and prompt structure
- Zero-shot and few-shot prompting
- Step-by-step problem-solving prompts
- Temperature and top-p sampling
- Structured output and Pydantic validation
- Prompt quality improvement

## 2. Golden Datasets

### Ticket dataset
Created 15 customer support tickets covering:
- Billing
- Technical
- Account

Each ticket includes an expected category and priority.

File: `golden_tickets.json`

### Resume dataset
Created five sample resumes with expected structured information:
- Name
- Skills
- Years of experience

File: `golden_resumes.json`

Both datasets were validated as valid JSON.

## 3. Classification Prompt Versions

Created three classification prompt versions:

| Version | Technique |
|---|---|
| V1 | Basic classification instructions |
| V2 | Role, Task, Constraints and Output format |
| V3 | Structured instructions with three few-shot examples |

Files:
- `classification_v1.txt`
- `classification_v2.txt`
- `classification_v3.txt`

The classification evaluation script is:
`evaluate_classification.py`

**Experiment status:** BLOCKED — API credits unavailable. The previous 0/15 outputs represent failed API requests, not actual classification accuracy. No accuracy comparison is claimed.

## 4. Chain-of-Thought Experiment

Prepared five word problems and two prompt styles:
- Direct answer
- Concise step-by-step explanation

File: `chain_of_thought_experiment.md`

**Experiment status:** Prepared; actual model comparison blocked by unavailable API credits.

## 5. Temperature and Top-p Experiment

Prepared a creative writing prompt for comparing:
- Temperature: 0, 0.7 and 1.2
- Top-p: 0.3 and 0.95
- Five repetitions for each setting

File: `sampling_experiment.md`

**Experiment status:** Prepared; actual model generations blocked by unavailable API credits.

## 6. Structured Resume Validation

Created a Pydantic model with:
- `name`: string
- `skills`: list of strings
- `years_experience`: integer

Executed the offline validation script.

File: `resume_validation.py`

### Actual validation results

| Metric | Result |
|---|---:|
| Total records | 5 |
| Valid records | 5 |
| Invalid records | 0 |
| Validation success | 100% |

Results saved in `resume_validation_results.json`.

Note: This validates the expected dataset, not AI-generated extraction results. Plain-text versus JSON-mode API comparison remains blocked.

## 7. Prompt Quality Improvement

Prepared three bad prompts and their improved versions:
1. Ticket classification
2. Resume extraction
3. Problem solving

File: `prompt_quality_experiment.md`

The improved prompts include clearer roles, specific instructions, constraints and output formats.

**Experiment status:** Qualitative comparison completed; API-based comparison blocked.

## 8. Key Concepts

### System prompt
Defines the assistant's role, behaviour and instructions.

### Zero-shot prompting
Asks the model to perform a task without providing examples.

### Few-shot prompting
Provides examples to guide the model's expected response.

### Chain-of-thought prompting
Requests visible intermediate steps or a concise explanation before the final answer.

### Temperature
Controls randomness in token selection. Lower values generally produce more predictable outputs.

### Top-p
Controls token selection using cumulative probability, also known as nucleus sampling.

### Structured output
Requests responses in a defined format such as JSON.

### Pydantic
Validates Python data against a defined schema and reports invalid data.

## 9. Limitations

The OpenAI API key was recognised, but API requests returned HTTP 429 because no API credits remained.

Therefore:
- Classification accuracy results were not measured.
- Chain-of-thought model comparison was not performed.
- Temperature and top-p generations were not performed.
- AI resume extraction and JSON-mode comparison were not performed.

No model-generated results or accuracy figures have been fabricated.

## 10. Conclusion

The golden datasets, three classification prompts, experiment designs, prompt improvements and offline Pydantic validation have been prepared.

Offline resume validation achieved 5 valid records out of 5, with zero invalid records.

The API-dependent experiments remain blocked until API credits become available.