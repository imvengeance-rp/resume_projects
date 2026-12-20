import os
from datetime import datetime
from typing import Any

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from psycopg.errors import UniqueViolation

app = FastAPI(title="Cloud-Edge Telemetry API", version="2.0.0")


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is required")
    return psycopg.connect(url)


@app.on_event("startup")
def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS telemetry_rejections (
                rejection_id BIGSERIAL PRIMARY KEY,
                event_id TEXT,
                reason TEXT NOT NULL,
                rejected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_telemetry_rejections_time
            ON telemetry_rejections(rejected_at DESC)
        """)


class Event(BaseModel):
    event_id: str = Field(min_length=1, max_length=128)
    device_id: str = Field(min_length=1, max_length=128)
    timestamp: datetime
    value: float


def record_rejection(event_id: str | None, reason: str):
    with connect() as conn:
        conn.execute(
            "INSERT INTO telemetry_rejections(event_id, reason) VALUES (%s, %s)",
            (event_id, reason),
        )


@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "service": "telemetry-api", "database": "ok"}
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")


@app.post("/telemetry/events", status_code=202)
def ingest(event: Event):
    if event.timestamp.tzinfo is None or event.timestamp.utcoffset() is None:
        record_rejection(event.event_id, "timestamp_missing_timezone")
        raise HTTPException(422, "timestamp must include timezone")
    try:
        with connect() as conn:
            conn.execute(
                """INSERT INTO telemetry_events(event_id, device_id, event_timestamp, value)
                   VALUES (%s, %s, %s, %s)""",
                (event.event_id, event.device_id, event.timestamp, event.value),
            )
    except UniqueViolation:
        record_rejection(event.event_id, "duplicate_event_id")
        raise HTTPException(409, "duplicate event_id")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "database unavailable")
    return {"status": "accepted", "event_id": event.event_id}


@app.get("/metrics")
def metrics():
    try:
        with connect() as conn:
            stored = conn.execute("SELECT COUNT(*) AS count FROM telemetry_events").fetchone()["count"]
            rejected = conn.execute("SELECT COUNT(*) AS count FROM telemetry_rejections").fetchone()["count"]
        return {"accepted": stored, "rejected": rejected, "stored_events": stored}
    except Exception:
        raise HTTPException(503, "database unavailable")
