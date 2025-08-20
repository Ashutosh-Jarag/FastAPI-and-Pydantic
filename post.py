from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Annotated, Literal
import json

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name of the patient')]
    city: Annotated[str, Field(..., description='City where the patient is living')]
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in meters')]
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kgs')]

    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @property
    def status(self) -> str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

def load_data():
    try:
        with open("patients.json", "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def save_data(data):
    with open("patients.json", "w") as file:
        json.dump(data, file, indent=2)

@app.get("/")
def root():
    return {"message": "Patient management system API"}

@app.get("/about")
def about():
    return {"message": "Fully functional API to manage your patient records"}

@app.get("/view")
def view():
    return load_data()

@app.get("/view/{patientId}")
def view_by_id(
    patientId: str = Path(..., description="The ID of the patient to retrieve", example='P001')
):
    data = load_data()
    for p in data:
        if p.get("id") == patientId:
            return p
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort(
    sort: str = Query(..., description="The field to sort by (age or id)"),
    order: str = Query(..., description="The order to sort by: asc or desc")
):
    data = load_data()
    if not data:
        raise HTTPException(status_code=404, detail="No patient records found")
    valid_fields = ['age', 'id']
    if sort not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Must be one of {valid_fields}")
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Order must be 'asc' or 'desc'")
    sorted_data = sorted(data, key=lambda x: x.get(sort, 0), reverse=(order == 'desc'))
    return sorted_data


@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()
    for p in data:
        if p.get("id") == patient.id:
            raise HTTPException(status_code=400, detail="Patient already exists")
    patient_dict = patient.model_dump()
    patient_dict['bmi'] = patient.bmi
    patient_dict['status'] = patient.status
    data.append(patient_dict)
    save_data(data)
    return JSONResponse(status_code=201, content={"message": "Patient created", "data": patient_dict})

