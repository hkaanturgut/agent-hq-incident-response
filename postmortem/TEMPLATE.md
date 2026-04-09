# Postmortem — P0: Production service degraded — high CPU detected

**Date:** 2026-04-09
**Severity:** P0
**Service:** `app-proddemo-prod` (Azure App Service)
**Issue:** see linked P0 issue

---

## Summary

The production health endpoint reported `status=degraded` with `alert_firing=true` and CPU at 95.0%. The root cause was hardcoded metric values in `app/health.py` that always returned `cpu=95.0` and `memory=80.0` instead of reading real system metrics via `psutil`. This caused the alert threshold check to always fire, permanently degrading the service and returning HTTP 503.

---

## Timeline

| Time (UTC) | Event |
|---|---|
| 2026-04-09 00:25:40 | Monitor detected degraded health: CPU=95.0%, mem=80.0%, alert_firing=true |
| 2026-04-09 00:26:17 | P0 issue opened, Copilot coding agent auto-assigned |
| 2026-04-09 ~00:30:00 | Root cause identified: hardcoded metrics in `app/health.py` |
| 2026-04-09 ~00:35:00 | Fix applied: replaced hardcoded values with `psutil` calls |
| 2026-04-09 ~00:36:00 | Tests pass, PR opened for review |

---

## Root Cause

`app/health.py` contained hardcoded return values `{"cpu": 95.0, "memory": 80.0}` with an explicit `# BUG` comment. This caused the `check_alert_thresholds()` call in `app/main.py` to always evaluate as `True` (CPU 95.0 > threshold 80), permanently triggering the degraded state and HTTP 503 responses.

---

## Impact

- All requests to `/health` returned HTTP 503 with `status=degraded`
- Alert was perpetually firing, masking any real CPU/memory incidents
- Dashboard showed incorrect system metrics

---

## Fix Applied

Replaced hardcoded values in `app/health.py` with real `psutil` calls:
- `psutil.cpu_percent(interval=1)` for CPU usage
- `psutil.virtual_memory().percent` for memory usage

---

## Lessons Learned

- Health metric collection code must be reviewed for hardcoded values before deployment
- CI should include an integration smoke test verifying health returns real system metrics

---

## Action Items

| Action | Owner | Due |
|---|---|---|
| Add test to assert health metrics are not hardcoded constants | On-call engineer | Next sprint |
| Review other monitoring functions for similar stubs | Team | Next sprint |
