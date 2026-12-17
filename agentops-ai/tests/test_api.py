from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_incident_analysis_returns_human_review():
    payload = {
        "title": "Payment API database timeouts",
        "service": "payments-api",
        "severity": "high",
        "description": "Requests fail with HTTP 500 and database connection pool exhausted",
        "logs": "ERROR db timeout: too many connections; connection pool exhausted"
    }
    response = client.post("/incidents/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["requires_human_approval"] is True
    assert "log_analysis" in body["workflow"]
    assert body["recommended_actions"]
    assert body["incident_id"].startswith("INC-")

def test_invalid_payload_rejected():
    response = client.post("/incidents/analyze", json={"title": "x"})
    assert response.status_code == 422
