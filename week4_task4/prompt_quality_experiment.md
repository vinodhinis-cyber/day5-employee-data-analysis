# Week 4 Task 4 — Prompt Quality Experiment

## Objective
Rewrite three vague prompts to make them clearer, more specific and easier to evaluate.

### Example 1 — Ticket Classification

**Bad prompt:**

Classify this ticket.

**Improved prompt:**

You are a customer support ticket classifier.

Classify the ticket into exactly one category:
- Billing
- Technical
- Account

Assign exactly one priority:
- High
- Medium
- Low

Return only valid JSON using this structure:

{
  "category": "Billing",
  "priority": "High"
}

Ticket: {ticket}

### Example 2 — Resume Extraction

**Bad prompt:**

Read this resume and give details.

**Improved prompt:**

You are a resume information extraction assistant.

Extract these fields:
- name: string
- skills: array of strings
- years_experience: integer

Do not invent missing information. Use an empty skills array if no skills are mentioned. Return only valid JSON.

Resume: {resume}

### Example 3 — Problem Solving

**Bad prompt:**

Solve this problem.

**Improved prompt:**

You are a mathematics tutor.

Solve the given problem accurately. Show the key calculation steps, explain the formula used, and provide the final answer with the correct unit.

Problem: {problem}

## Comparison

| Quality factor | Bad prompts | Improved prompts |
|---|---|---|
| Instructions | Vague | Specific |
| Context | Limited | Role and task included |
| Output format | Unspecified | Clearly defined |
| Constraints | Missing | Explicit |
| Expected result | Unpredictable | Easier to evaluate |

## Experiment Status

Three prompts have been rewritten and compared qualitatively.

Actual API-based output comparison: BLOCKED — API credits unavailable.