from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json, os

app = FastAPI(title="Open-Pit HSE Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "hse_data.json"

class IncidentItem(BaseModel):
    type: str
    desc: str
    rca: str
    capa: str
    status: str = "در حال پیگیری"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"incidents": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.get("/api/incidents")
def get_incidents():
    return load_data()["incidents"]

@app.post("/api/incidents")
def add_incident(item: IncidentItem):
    data = load_data()
    data["incidents"].insert(0, item.dict())
    save_data(data)
    return {"message": "گزارش حادثه با موفقیت ذخیره شد", "data": item}
