from fastapi import FastAPI, Path, HTTPException, Query
import json

app = FastAPI()


def load_data():
    with open("patients.json", "r") as file:
        data = json.load(file)
    return data


@app.get("/")
def root():
    return {"message": "Patient management system API"}


@app.get("/about")
def about():
    return {"message":"FUlly functional API to manage your patient records"}


@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/view/{patientId}")
def viewbyid(patientId: str = Path(..., description="The ID of the patient to retrieve", exmaple = 'P000')):
    data = load_data()
    for patient in data:
        if patient["patientId"] == patientId:       
            return patient
    raise HTTPException(status_code=404, detail="User not found")


@app.get("/sort")
def sort(
    sort: str = Query(..., description="The field to sort by"),
    order: str = Query(..., description="The order to sort by")
):
    field = ['age', 'patientId']
    if sort not in field:
        raise HTTPException(status_code=404, detail=f"Field not found. Available: {field}")
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=404, detail="Order must be 'asc' or 'desc'")
    
    data = load_data()
    sort_order = True if order == 'desc' else False
    sorted_data = sorted(data, key=lambda x: x.get(sort, 0), reverse=sort_order)
    return sorted_data

