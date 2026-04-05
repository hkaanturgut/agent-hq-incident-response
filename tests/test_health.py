from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_ping():
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_returns_200():
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert "cpu_percent" in response.json()
    assert "memory_percent" in response.json()


# BUG: missing test — when alert_firing=True, status should be "degraded" and HTTP 503
# BUG: missing test — when CPU > 80 or memory > 85, alert_firing should be True
