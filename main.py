from fastapi import FastAPI, Path, HTTPException, Query
import json
app = FastAPI()

def load_data():
    with open('patients.json') as f:
        data = json.load(f)
    return data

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