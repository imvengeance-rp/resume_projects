import os
from datetime import datetime, timezone
from threading import Lock
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Cloud-Edge Telemetry API", version="1.0.0")
_lock = Lock()
_events: dict[str, dict[str, Any]] = {}
_accepted = 0
_rejected = 0

class Event(BaseModel):
    event_id: str = Field(min_length=1, max_length=128)
    device_id: str = Field(min_length=1, max_length=128)
    timestamp: datetime
    value: float

@app.get("/health")
def health():
    return {"status": "ok", "service": "telemetry-api"}

@app.post("/telemetry/events", status_code=202)
def ingest(event: Event):
    global _accepted, _rejected
    if not event.timestamp.tzinfo:
        with _lock: _rejected += 1
        raise HTTPException(422, "timestamp must include timezone")
    with _lock:
        if event.event_id in _events:
            _rejected += 1
            raise HTTPException(409, "duplicate event_id")
        _events[event.event_id] = event.model_dump(mode="json")
        _accepted += 1
    return {"status": "accepted", "event_id": event.event_id}

@app.get("/metrics")
def metrics():
    with _lock:
        return {"accepted": _accepted, "rejected": _rejected, "stored_events": len(_events)}
