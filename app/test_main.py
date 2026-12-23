from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_and_notes_flow():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    created = client.post("/notes", json={"text": "first note"})
    assert created.status_code == 201
    note_id = created.json()["id"]

    listed = client.get("/notes")
    assert listed.status_code == 200
    assert str(note_id) in {str(k) for k in listed.json().keys()}
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_and_notes():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    created = client.post("/notes", json={"text": "first note"})
    assert created.status_code == 201
    nid = created.json()["id"]

    listed = client.get("/notes")
    assert listed.status_code == 200
    assert str(nid) in {str(k) for k in listed.json().keys()}
    