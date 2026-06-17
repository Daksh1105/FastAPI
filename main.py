from fastapi import FastAPI, Path, HTTPException, Query
from pydantic import BaseModel, Field, computed_field
from typing import Literal, Annotated, Optional
from fastapi.responses import JSONResponse
import json

app = FastAPI()

class Patient(BaseModel):
    
    id: str = Field(..., description="The unique identifier for the patient")
    name: str = Field(..., description="The name of the patient")
    city: str = Field(..., description="The city where the patient lives")
    age: int = Field(..., description="The age of the patient")
    gender: Annotated[Literal['Male', 'Female', 'Other'], Field(..., description="The gender of the patient")]
    height: float = Field(..., description="The height of the patient in meters")
    weight: float = Field(..., description="The weight of the patient in kilograms")
    
    @computed_field
    @property
    def bmi(self) -> float:
        if self.height > 0:
            return self.weight / (self.height ** 2)
        return 0
    
    @computed_field
    @property   
    def health_status(self) -> str:
        bmi_value = self.bmi
        if bmi_value < 18.5:
            return "Underweight"
        elif 18.5 <= bmi_value < 25:
            return "Normal weight"
        elif 25 <= bmi_value < 30:
            return "Overweight"
        else:
            return "Obese"


class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(None, description="The name of the patient")]
    city: Annotated[Optional[str], Field(None, description="The city where the patient lives")]
    age: Annotated[Optional[int], Field(None, description="The age of the patient")]
    gender: Annotated[Optional[Literal['Male', 'Female', 'Other']], Field(None, description="The gender of the patient")]
    height: Annotated[Optional[float], Field(None, description="The height of the patient in meters")]
    weight: Annotated[Optional[float], Field(None, description="The weight of the patient in kilograms")]


def load_data():
    with open('patients.json') as f:
        data = json.load(f)
    return data

def write_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent=4)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/daksh")
def read_daksh():
    return {"Hello": "Daksh"}

@app.get("/view")
def read_view():
    data = load_data()
    return data

@app.get("/view/{patient_id}")
def read_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")


@app.get("/sort")
def read_sorted(sort_by: str = Query(..., description="The field to sort by (e.g., 'age')"), order: str = Query("asc", description="The sort order ('asc' for ascending, 'desc' for descending")):
    data = load_data()
    valid_fields = ['age', 'height', 'weight', 'bmi']  # Add more fields as necessary

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail="Invalid sort field")
    
    order_fields = ['asc', 'desc']
    if order not in order_fields:
        raise HTTPException(status_code=400, detail="Invalid sort order")
    
    ordered = True if order == 'desc' else False

    sorted_data = dict(sorted(data.items(), key=lambda item: item[1][sort_by], reverse=ordered))
    return sorted_data


@app.post("/add")
def add_patient(patient: Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    
    data[patient.id] = patient.dict()
    write_data(data)
    return JSONResponse(content={"message": "Patient added successfully"}, status_code=201)


@app.put("/update/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    existing_patient = data[patient_id]
    update_data = patient_update.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        existing_patient[key] = value

    existing_patient['id'] = patient_id  # Ensure the ID remains unchanged
    existing_patient = Patient(**existing_patient).model_dump(exclude = 'id')  # Recalculate computed fields
    
    data[patient_id] = existing_patient
    write_data(data)
    return JSONResponse(content={"message": "Patient updated successfully"}, status_code=200)


@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    del data[patient_id]
    write_data(data)
    return JSONResponse(content={"message": "Patient deleted successfully"}, status_code=200)