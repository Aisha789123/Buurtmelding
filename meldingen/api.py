from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from meldingen import db
from meldingen.rules import CATEGORIES, TRANSITIONS, can_change, validate_new

app = FastAPI(title="Buurtmelding")
app.mount("/static", StaticFiles(directory="static"), name="static")
db.init_db()


class NewMelding(BaseModel):
    category: str
    description: str
    lat: float
    lng: float


class StatusChange(BaseModel):
    status: str


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/categories")
def categories():
    return CATEGORIES


@app.get("/api/meldingen")
def list_meldingen(status: str | None = None):
    if status and status not in TRANSITIONS:
        raise HTTPException(400, "Onbekende status")
    return db.list_all(status)


@app.post("/api/meldingen", status_code=201)
def create_melding(melding: NewMelding):
    errors = validate_new(melding.model_dump())
    if errors:
        raise HTTPException(400, errors)

    return db.create(melding.category, melding.description.strip(), melding.lat, melding.lng)


@app.patch("/api/meldingen/{melding_id}/status")
def change_status(melding_id: int, change: StatusChange):
    melding = db.get(melding_id)
    if not melding:
        raise HTTPException(404, "Melding niet gevonden")

    if not can_change(melding["status"], change.status):
        allowed = ", ".join(TRANSITIONS[melding["status"]]) or "geen"
        raise HTTPException(400, f"Van '{melding['status']}' kan alleen naar: {allowed}")

    return db.update_status(melding_id, change.status)
