# Claude (AI) yardımıyla yazıldı.
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from uuid import uuid4
from datetime import datetime, timezone
from fastapi import Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import json
import logging
import os
import time


class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "student_id": os.getenv("STUDENT_ID", "unknown")
        })


logger = logging.getLogger("notes-service")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)


app = FastAPI(title="Notes Service")
REQUESTS = Counter("http_requests_total", "Total requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request duration", ["path"])

@app.middleware("http")
async def track_metrics(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = route.path if route else "unknown"
    REQUESTS.labels(request.method, path, response.status_code).inc()
    LATENCY.labels(path).observe(time.perf_counter() - start)
    return response

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)


class Note(BaseModel):
    id: str
    title: str
    content: str
    created_at: datetime


# Temporary in-memory storage
notes = {}


@app.get("/health")
def health():
    logger.info("Health check requested")
    return {"status": "ok"}


@app.post("/notes", response_model=Note, status_code=201)
def create_note(note: NoteCreate):
    # Title "error" triggers a failure on purpose, to produce error logs
    if note.title == "error":
        logger.error("Simulated failure while creating note")
        raise HTTPException(status_code=500, detail="Simulated error")

    note_id = str(uuid4())

    new_note = Note(
        id=note_id,
        title=note.title,
        content=note.content,
        created_at=datetime.now(timezone.utc)
    )

    notes[note_id] = new_note

    logger.info(f"Note created: {note_id}")

    return new_note


@app.get("/notes", response_model=list[Note])
def get_notes(delay: float = Query(0, ge=0, le=5)):
    time.sleep(delay)
    logger.info("All notes requested")
    return list(notes.values())


@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: str):
    if note_id not in notes:
        logger.warning(f"Note not found: {note_id}")
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    logger.info(f"Note retrieved: {note_id}")
    return notes[note_id]