import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app import app

if not os.environ.get("DATABASE_URL"):
    pytest.skip("DATABASE_URL is required for PostgreSQL integration tests", allow_module_level=True)

client = TestClient(app)


def event_payload(event_id=None):
    return {
        "event_id": event_id or f"evt-{uuid4()}",
        "device_id": "device-1",
        "timestamp": "2026-01-01T00:00:00Z",
        "value": 12.5,
    }


def test_health_includes_database_status():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_ingest_is_persisted_and_metrics_count_it():
    payload = event_payload()
    response = client.post("/telemetry/events", json=payload)
    assert response.status_code == 202
    assert client.get("/telemetry/events-not-a-route").status_code == 404
    metrics = client.get("/metrics").json()
    assert metrics["accepted"] >= 1
    assert metrics["stored_events"] >= 1


def test_duplicate_event_id_is_rejected_and_counted():
    payload = event_payload()
    assert client.post("/telemetry/events", json=payload).status_code == 202
    assert client.post("/telemetry/events", json=payload).status_code == 409
    assert client.get("/metrics").json()["rejected"] >= 1


def test_timezone_is_required():
    payload = event_payload()
    payload["timestamp"] = "2026-01-01T00:00:00"
    assert client.post("/telemetry/events", json=payload).status_code == 422
