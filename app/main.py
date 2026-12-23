import json, logging, time
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"ts": self.formatTime(record), "level": record.levelname.lower(), "msg": record.getMessage(), "student": "omarhussein20222022009"})

logger = logging.getLogger("notes_app")
logger.setLevel(logging.INFO)
h = logging.StreamHandler()
h.setFormatter(JsonFormatter())
logger.handlers = [h]

app = FastAPI(title="ESOF401 Notes")
REQ_COUNT = Counter("http_requests_total", "Requests", ["method", "endpoint", "status"])
REQ_LATENCY = Histogram("http_request_duration_seconds", "Latency", ["endpoint"])
notes_db, next_id = {}, 1

class NoteIn(BaseModel):
    text: str

@app.middleware("http")
async def observe(request, call_next):
    t0 = time.perf_counter()
    res = await call_next(request)
    REQ_COUNT.labels(request.method, request.url.path, res.status_code).inc()
    REQ_LATENCY.labels(request.url.path).observe(time.perf_counter() - t0)
    return res

@app.get("/health")
def health():
    logger.info("health ok")
    return {"status": "ok"}

@app.get("/notes")
def list_notes():
    return notes_db

@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    global next_id
    if not note.text.strip():
        logger.warning("empty note")
        raise HTTPException(status_code=400, detail="empty")
    nid = next_id; next_id += 1; notes_db[nid] = note.text
    logger.info(f"created {nid}")
    return {"id": nid, "text": note.text}

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    if note_id not in notes_db:
        logger.error(f"missing {note_id}")
        raise HTTPException(status_code=404, detail="not found")
    del notes_db[note_id]
    return {"deleted": note_id}

@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest().decode(), media_type=CONTENT_TYPE_LATEST)
