# Employee Data Analysis and API Testing Project

## Project Overview

This project includes employee data analysis using Python and Pandas, along with API development and integration testing using FastAPI, SQLAlchemy, and pytest.

The data analysis explores salary differences across departments and the relationship between employee age and salary. Matplotlib is used to create visualisations.

The API testing work covers customer endpoints, employee endpoints, and webhook functionality.

## Project Features

### Employee Data Analysis
- Data cleaning and analysis using Pandas.
- Salary comparison across departments.
- Analysis of age and salary relationships.
- Visualisations using Matplotlib.

### API Development
- Customer CRUD operations.
- Employee API endpoints.
- API key authentication.
- Webhook signature validation using HMAC.

### Integration Testing
- Integration tests using pytest and FastAPI TestClient.
- Separate SQLite test database.
- Tests for successful requests and erro responses.
- Webhook tests for valid, tampered, and missing signatures.
- Test coverage reporting using pytest-cov.

## Project Files

- `analysis.ipynb` – Data cleaning, analysis and visualisations.
- `analysis.html` – Exported HTML report.
- `report_summary.md` – Summary of findings and recommendations.
- `reports/figures/` – Saved charts.
- `src/` – API application, database, models, schemas and security modules.
- `tests/` – Integration test files and fixtures.

## Requirements

Python 3 and the packages listed in `requirements.txt` are required.

## Installation

1. Open the project folder in VS Code.
2. Activate your virtual environment.
3. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

## Running the Data Analysis

Start Jupyter:

```powershell
py -m jupyter notebook
```

Open `analysis.ipynb` and run the notebook cells.

## Running the API

Start the Customer API:

```powershell
py -m uvicorn src.customer_api:app --reload
```

## Running Tests

Run all tests:

```powershell
py -m pytest -v
```

Run tests with coverage:

```powershell
py -m pytest --cov=src --cov-report=term-missing
```

## Test Results

- Total tests: 23
- Passed: 23
- Customer API, Employee API and Webhook tests included.

## Visualisations

The data analysis includes:

1. Bar chart
2. Histogram
3. Scatter plot
4. Line chart
5. Box plot


---

# Resume Analyzer API

## Project Overview

The Resume Analyzer API is a Python-based application that analyzes resumes against a given job description. It extracts candidate skills and identifies matched and missing skills using an OpenAI language model.

The application is built using FastAPI and supports PDF and TXT resume files.

## Features

- Resume upload using PDF and TXT formats.
- Resume text extraction.
- Job description and resume comparison.
- Matched and missing skill identification.
- Candidate skill matching score.
- Structured JSON responses.
- Input validation and error handling.
- Retry handling for invalid model responses.
- Request ID and logging support.

## Architecture

1. User submits a resume and job description.
2. FastAPI validates the submitted information.
3. Resume text is extracted.
4. The OpenAI model analyzes the resume against the job description.
5. The API validates the model response.
6. The API returns matched skills, missing skills, reasoning, and matching score.

## Technologies Used

- Python
- FastAPI
- OpenAI API
- PyMuPDF
- Pydantic
- Tiktoken
- Pytest

## Running the Resume Analyzer API

From the project root, activate your virtual environment and install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

Configure your OpenAI API key in the `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

Start the API:

```powershell
python -m uvicorn week3_assessment.resume_analyzer.analyzer_api.main:app --host 127.0.0.1 --port 8000
```

Open the API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze a resume |

## Testing

Run the Resume Analyzer API tests:

```powershell
python -m pytest week3_assessment/resume_analyzer/tests/test_analyzer_api.py -v
```

Run tests with coverage:

```powershell
python -m pytest week3_assessment/resume_analyzer/tests/test_analyzer_api.py --cov=week3_assessment.resume_analyzer.analyzer_api.main --cov-report=term-missing
```

## Limitations

- Model-generated results may contain incorrect or incomplete information.
- Resume formatting can affect text extraction.
- API usage requires an active OpenAI API billing account.
- The matching score is based on extracted skills and should not be treated as a final hiring decision.

## Fairness and Responsible Use

- The system should support recruiters, not replace human decision-making.
- Resume analysis may contain errors or reflect biases in the model.
- Candidates should be evaluated using job-related skills and evidence.
- Recruiters should review results before making employment decisions.
- Sensitive personal information should not be used unnecessarily.


## Example API Request

Start the Resume Analyzer API first.

### Using resume text

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "job_description=Python Developer with SQL and FastAPI experience" \
  -F "resume_text=Candidate has 3 years of Python, SQL and Django experience."
```

### Using a resume file

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "job_description=Python Developer with SQL experience" \
  -F "resume_file=@resume.txt"
```

The API returns structured JSON containing:
- Candidate name
- Matched skills
- Missing skills
- Matching score
- Reasoning
- Token usage and estimated cost
