
# Employee Data Analysis and API Testing Project

## Project Overview

This project includes employee data analysis using Python and Pandas, API development using FastAPI, machine learning ticket classification, and integration testing using pytest.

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

### Machine Learning and Ticket Prediction
- Ticket category classification using TF-IDF and Logistic Regression.
- Priority prediction using a trained classification model.
- Models saved using joblib.
- FastAPI prediction endpoint.
- Model loading once during application startup.
- Input validation using Pydantic.

### Integration Testing
- Integration tests using pytest and FastAPI TestClient.
- Tests for successful requests and error responses.
- Employee API and ticket prediction tests.
- Webhook tests for valid, tampered, and missing signatures.
- Test coverage reporting using pytest-cov.

## Project Files

- `analysis.ipynb` - Data cleaning, analysis and visualisations.
- `analysis.html` - Exported HTML report.
- `report_summary.md` - Summary of findings and recommendations.
- `reports/figures/` - Saved charts.
- `src/` - API application, database, models, schemas and security modules.
- `tests/` - Integration test files and fixtures.
- `week3_assessment/` - Machine learning assessment scripts and saved models.
- `week3_assessment/category_model.joblib` - Trained category model.
- `week3_assessment/priority_model.joblib` - Trained priority model.

## Requirements

Python 3 and the packages listed in `requirements.txt` are required.

## Installation

1. Open the project folder in VS Code.
2. Activate your virtual environment.
3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Running the Data Analysis

Start Jupyter:

```powershell
python -m jupyter notebook
```

Open `analysis.ipynb` and run the notebook cells.

## Running the APIs

### Customer API

```powershell
python -m uvicorn src.customer_api:app --reload
```

### Employee and Ticket Prediction API

```powershell
python -m uvicorn src.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## Ticket Prediction API

### POST /predict

Accepts ticket text and returns the predicted category, priority and confidence.

Example request:

```json
{
  "text": "I was charged twice for my subscription"
}
```

Example response (actual values depend on the trained models):

```json
{
  "category": "Billing",
  "priority": "Low",
  "confidence": 0.53
}
```

### GET /health

Checks whether the API is running.

Example response:

```json
{
  "status": "ok"
}
```

### Input Validation

Empty or whitespace-only ticket text is rejected with HTTP 422.

## Running Tests

Run all tests:

```powershell
python -m pytest -v
```

Run the employee and ticket prediction API tests:

```powershell
python -m pytest tests/test_main.py -v
```

Run tests with coverage:

```powershell
python -m pytest --cov=src --cov-report=term-missing
```

## Test Results

The Week 3 ticket prediction and employee API test suite contains 11 tests.

- Passed: 11
- Failed: 0

## Visualisations

The data analysis includes:

1. Bar chart
2. Histogram
3. Scatter plot
4. Line chart
5. Box plot
