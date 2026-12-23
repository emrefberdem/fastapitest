
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_note():
    response = client.post("/notes", json={
        "title": "Test Note",
        "content": "This is a test note."
    })

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Test Note"
    assert data["content"] == "This is a test note."
    assert "id" in data
    assert "created_at" in data


def test_get_notes():
    response = client.get("/notes")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_note():
    create_response = client.post("/notes", json={
        "title": "Specific Note",
        "content": "Testing note retrieval."
    })

    note_id = create_response.json()["id"]

    response = client.get(f"/notes/{note_id}")

    assert response.status_code == 200
    assert response.json()["id"] == note_id
    assert response.json()["title"] == "Specific Note"


def test_note_not_found():
    response = client.get("/notes/nonexistent-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found"


def test_create_note_invalid_data():
    response = client.post("/notes", json={
        "title": "",
        "content": "Invalid note"
    })

    assert response.status_code == 422
