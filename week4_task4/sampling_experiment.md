# Week 4 Task 4 — Temperature and Top-p Experiment

## Objective
Study how temperature and top-p influence the variation and creativity of generated responses.

## Creative Prompt

Write a short, imaginative story (approximately 100 words) about a robot that discovers a hidden garden inside an abandoned city. Give the story a surprising ending.

## Experiment A — Temperature

Run the same prompt five times at each temperature:

| Temperature | Number of runs | Status |
|---:|---:|---|
| 0 | 5 | BLOCKED — API credits unavailable |
| 0.7 | 5 | BLOCKED — API credits unavailable |
| 1.2 | 5 | BLOCKED — API credits unavailable |

## Experiment B — Top-p

Compare the same prompt using:

| Top-p | Number of runs | Status |
|---:|---:|---|
| 0.3 | 5 | BLOCKED — API credits unavailable |
| 0.95 | 5 | BLOCKED — API credits unavailable |

## Concepts

### Temperature
Temperature controls randomness in token selection. Lower values generally produce more predictable outputs, while higher values can produce more varied outputs.

### Top-p
Top-p, also called nucleus sampling, limits token selection to a group of likely tokens whose cumulative probability reaches the specified threshold.

## Expected Observation

- Temperature 0: generally more consistent responses.
- Temperature 0.7: potentially more varied responses.
- Temperature 1.2: potentially more creative and unpredictable responses.
- Top-p 0.3: narrower token selection.
- Top-p 0.95: broader token selection.

These are theoretical expectations, not measured results.

## Experiment Status

The experiment design is complete. Actual model generations and comparisons are blocked because API credits are unavailable. No generated results are claimed.