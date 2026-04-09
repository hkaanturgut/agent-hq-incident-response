from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse
from app.health import get_health_status
from app.alerts import check_alert_thresholds

app = FastAPI(title="Prod API", version="1.0.0")


@app.get("/ping")
def ping():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index():
    status = get_health_status()
    alert = check_alert_thresholds(status["cpu"], status["memory"])
    health_status = "degraded" if alert else "healthy"

    color = "#d32f2f" if alert else "#388e3c"
    emoji = "🔴" if alert else "🟢"
    label = "DEGRADED — Incident Active" if alert else "HEALTHY — All Systems Normal"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="5" />
  <title>PagerDuty at 3AM — System Status</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0d1117; color: #e6edf3; display: flex; align-items: center; justify-content: center; min-height: 100vh; }}
    .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 48px 64px; text-align: center; max-width: 520px; width: 100%; }}
    .badge {{ display: inline-block; background: {color}22; border: 2px solid {color}; color: {color}; border-radius: 999px; padding: 8px 24px; font-size: 14px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 32px; }}
    h1 {{ font-size: 28px; font-weight: 700; margin-bottom: 8px; }}
    .subtitle {{ color: #8b949e; font-size: 14px; margin-bottom: 36px; }}
    .metrics {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 32px; }}
    .metric {{ background: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 20px; }}
    .metric-value {{ font-size: 32px; font-weight: 700; color: {color}; }}
    .metric-label {{ font-size: 12px; color: #8b949e; margin-top: 4px; text-transform: uppercase; letter-spacing: 1px; }}
    .footer {{ font-size: 12px; color: #484f58; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="badge">{emoji} {label}</div>
    <h1>PagerDuty at 3AM</h1>
    <p class="subtitle">GitHub Copilot Dev Days — Live Demo</p>
    <div class="metrics">
      <div class="metric">
        <div class="metric-value">{status["cpu"]:.1f}%</div>
        <div class="metric-label">CPU Usage</div>
      </div>
      <div class="metric">
        <div class="metric-value">{status["memory"]:.1f}%</div>
        <div class="metric-label">Memory Usage</div>
      </div>
    </div>
    <p class="footer">Auto-refreshes every 5s &nbsp;·&nbsp; Status: <strong>{health_status}</strong></p>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html)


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
