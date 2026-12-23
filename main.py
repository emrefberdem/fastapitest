
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from uuid import uuid4
from datetime import datetime, timezone
import logging
import json


# JSON logging configuration
class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "message": record.getMessage(),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })


logger = logging.getLogger("notes-service")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)


app = FastAPI(title="Notes Service")


# Data models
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


# 1. Health check
@app.get("/health")
def health():
    logger.info("Health check requested")
    return {"status": "ok"}


# 2. Create a note
@app.post("/notes", response_model=Note, status_code=201)
def create_note(note: NoteCreate):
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


# 3. List all notes
@app.get("/notes", response_model=list[Note])
def get_notes():
    logger.info("All notes requested")
    return list(notes.values())


# 4. Get a specific note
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
