from fastapi import FastAPI, Response
from app.health import get_health_status
from app.alerts import check_alert_thresholds

app = FastAPI(title="Prod API", version="1.0.0")


@app.get("/ping")
def ping():
    return {"status": "ok"}


@app.get("/health")
def health(response: Response):
    """
    Health check endpoint.
    Returns current system health status and alert state.
    """
    status = get_health_status()
    alert = check_alert_thresholds(status["cpu"], status["memory"])

    health_status = "degraded" if alert else "healthy"

    if alert:
        response.status_code = 503

    return {
        "status": health_status,
        "cpu_percent": status["cpu"],
        "memory_percent": status["memory"],
        "alert_firing": alert,
    }
