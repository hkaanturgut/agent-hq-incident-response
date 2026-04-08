# Agent PR Review Template

All AI agents reviewing PRs in this repo must follow this output format exactly.
Use your own agent name in the header (e.g. `## Claude Code Review` or `## Codex Code Review`).

---

## [Agent Name] Code Review

### ✅ / ❌ Threshold Consistency
State PASS or FAIL. Cite exact file and line number for both `app/alerts.py` and `infra/monitoring.tf`.
CPU must be 80, memory must be 85. Values must be identical across both files.

### ✅ / ❌ Health Logic
State PASS or FAIL. Cite file and line. Confirm `"degraded"` is returned when alert fires and `"healthy"` when not.

### ✅ / ❌ HTTP Status Codes
State PASS or FAIL. Cite file and line. Confirm HTTP 503 on degraded, HTTP 200 on healthy.

### ✅ / ❌ Test Coverage
State PASS or FAIL. List each test by name and line number. Must cover:
- Healthy path (HTTP 200)
- Degraded path (HTTP 503)
- `alert_firing=True` when CPU > 80 or memory > 85

### ✅ / ❌ Secrets / Credentials
State PASS or FAIL. Confirm no hardcoded credentials, secrets, or Azure subscription IDs anywhere in the diff.

### ✅ / ❌ Rollback Plan
State PASS or FAIL. Confirm the PR description includes a rollback plan. Fail if the description is empty or missing this section.

---

**Score: X/10** — One sentence explaining the score. Deduct points for each FAIL above.
