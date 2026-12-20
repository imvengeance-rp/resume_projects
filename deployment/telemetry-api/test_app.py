from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_ingest_and_metrics():
    response = client.post("/telemetry/events", json={
        "event_id": "evt-test-1", "device_id": "device-1",
        "timestamp": "2026-01-01T00:00:00Z", "value": 12.5
    })
    assert response.status_code == 202
    assert client.get("/metrics").json()["accepted"] >= 1

def test_duplicate_rejected():
    payload = {"event_id": "evt-duplicate-test", "device_id": "device-1",
               "timestamp": "2026-01-01T00:00:00Z", "value": 1}
    assert client.post("/telemetry/events", json=payload).status_code == 202
    assert client.post("/telemetry/events", json=payload).status_code == 409
