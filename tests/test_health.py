from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_ping():
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_healthy_when_no_alert():
    with patch("app.main.get_health_status", return_value={"cpu": 10.0, "memory": 50.0}):
        with patch("app.main.check_alert_thresholds", return_value=False):
            response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["alert_firing"] is False


def test_health_degraded_when_alert_firing():
    with patch("app.main.get_health_status", return_value={"cpu": 85.0, "memory": 50.0}):
        with patch("app.main.check_alert_thresholds", return_value=True):
            response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
    assert response.json()["alert_firing"] is True


def test_health_response_structure():
    response = client.get("/health")
    assert response.status_code in (200, 503)
    assert "status" in response.json()
    assert "cpu_percent" in response.json()
    assert "memory_percent" in response.json()
