import json
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

# Existing employee data
DATA_FILE = Path(__file__).with_name("employees.json")

# Trained model locations
MODEL_DIR = Path(__file__).resolve().parent.parent / "week3_assessment"


# Load models once when the API starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.category_model = joblib.load(MODEL_DIR / "category_model.joblib")

    app.state.priority_model = joblib.load(MODEL_DIR / "priority_model.joblib")

    print("Ticket prediction models loaded successfully!")

    yield


app = FastAPI(lifespan=lifespan)


# Employee input validation
class Employee(BaseModel):
    name: str = Field(min_length=1)
    salary: float = Field(gt=0)


# Ticket input validation
class TicketRequest(BaseModel):
    text: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Ticket text cannot be empty")
        return value.strip()


# Health endpoint
@app.get("/health")
def health():
    return {"status": "ok"}


# Existing employee endpoints
def load_employees():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


@app.get("/employees")
def get_employees():
    return load_employees()


@app.get("/employees/{name}")
def get_employee(name: str):
    employees = load_employees()

    for employee in employees:
        if employee["name"].lower() == name.lower():
            return employee

    raise HTTPException(status_code=404, detail="Employee not found")


@app.post("/employees", status_code=201)
def create_employee(employee: Employee):
    employees = load_employees()
    employees.append(employee.model_dump())

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(employees, file, indent=4)

    return employee


# Ticket prediction endpoint
@app.post("/predict")
def predict_ticket(ticket: TicketRequest, request: Request):

    text = [ticket.text]

    category_model = request.app.state.category_model
    priority_model = request.app.state.priority_model

    # Predict category
    category = category_model.predict(text)[0]
    category_probabilities = category_model.predict_proba(text)[0]
    category_confidence = float(category_probabilities.max())

    # Predict priority
    priority = priority_model.predict(text)[0]
    priority_probabilities = priority_model.predict_proba(text)[0]
    priority_confidence = float(priority_probabilities.max())

    # Combined confidence
    confidence = (category_confidence + priority_confidence) / 2

    return {
        "category": str(category),
        "priority": str(priority),
        "confidence": round(confidence, 2),
    }
