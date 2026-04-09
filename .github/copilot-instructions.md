# Copilot Instructions - pagerduty-at-3am

## Purpose

This repository is a production-incident simulation for GitHub Copilot Dev Days Toronto 2026.
Treat every change like a real P0 production fix.

Primary goal:
- Detect health anomalies automatically
- Create a P0 issue with raw telemetry
- Assign Copilot coding agent to investigate and fix
- Request parallel platform-agent reviews (Claude and Codex)

## Tech Stack

- Python 3.12
- FastAPI
- Terraform with azurerm provider ~> 3.0
- Azure App Service + Azure Monitor
- GitHub Actions

## Repository Layout

- `app/main.py`: API endpoints (`/ping`, `/health`)
- `app/health.py`: CPU and memory sampling using `psutil`
- `app/alerts.py`: threshold-based alert logic
- `app/config.py`: environment-driven config
- `tests/test_health.py`: endpoint behavior tests
- `tests/test_alerts.py`: threshold unit tests
- `infra/main.tf`: resource group, plan, web app
- `infra/monitoring.tf`: Azure Monitor alert + action group
- `infra/variables.tf`: IaC inputs
- `infra/outputs.tf`: IaC outputs
- `.github/workflows/ci.yml`: lint/test/terraform validate
- `.github/workflows/monitor.yml`: health probe -> issue -> agent assignment -> review mentions
- `AGENTS.md`: role contracts for Copilot/Claude/Codex agents
- `postmortem/TEMPLATE.md`: postmortem template

## Production Naming Convention

Use `{type}-{workload}-{environment}`.

Examples used here:
- Resource group: `rg-proddemo-prod`
- App service: `app-proddemo-prod`
- CPU alert: `alert-cpu-proddemo-prod`
- Action group: `ag-oncall-prod`

## Source of Truth Rules

These rules are mandatory and must be preserved in all changes.

1. Threshold consistency:
   - CPU threshold must be consistent between `app/alerts.py` and `infra/monitoring.tf`
   - Memory threshold in app logic must remain coherent with monitoring intent

2. Health behavior contract:
   - If alert is firing, status must be `degraded`
   - Degraded responses should use HTTP 503
   - Healthy responses should use HTTP 200

3. Test coverage contract:
   - Any logic change must include or update tests
   - Health tests must cover both healthy and degraded states
   - Alert tests must validate threshold crossing behavior

4. Security and safety:
   - Never hardcode credentials, secrets, or private subscription details
   - Use environment variables for operational settings

## Workflow Behavior (monitor.yml)

The monitor workflow is intentionally opinionated and should remain stable:
- Runs on schedule every 5 minutes and `workflow_dispatch`
- Probes `/health`
- Detects anomalies: `status=degraded` + `alert_firing=true` → anomaly confirmed
- Opens a `P0` issue only when no open P0 exists
- Assigns Copilot coding agent through GraphQL using OAuth token secret
- Waits for agent-created PR and readiness
- Mentions `@claude[agent]` and `@codex[agent]` for review with a delay between comments

Important review orchestration constraints:
- Keep the delay between reviewer mentions to reduce race conditions
- Reviewer prompts must instruct agents not to modify PR metadata

## PR and Branch Rules

- Never commit directly to `main`
- Use:
  - `fix/{issue-number}-{short-description}` for incident fixes
  - `feature/{issue-number}-{short-description}` for feature work

**REQUIRED: Every PR must include a complete description.** Use the sections in `.github/PULL_REQUEST_TEMPLATE.md`:
- **Summary** — what this PR does
- **Root Cause** — what was broken and why (file, line, logic error)
- **Fix Applied** — the exact change made
- **How to Test** — steps to verify (include `curl` commands for `/health`)
- **Rollback Plan** — how to revert if this breaks production

Leaving the PR description empty or incomplete is a failure to follow incident response protocol.

## Platform Agent Constraints

When generating review requests or instructions for platform agents:
- Explicitly state: do not modify PR title, description, labels, or branch name
- Ask for file-specific review with concrete fixes

Do not allow automation to drift PR metadata during review.

## Coding Style

- Keep changes minimal and scoped to incident/root cause
- Avoid unrelated refactors
- Preserve existing structure unless a change is required for correctness
- Prefer clear, deterministic logic over clever code

## Local Development Commands

Install:
```bash
pip install -r requirements.txt
```

Run app:
```bash
uvicorn app.main:app --reload
```

Lint:
```bash
flake8 app/ tests/ --max-line-length=100 --ignore=E501
```

Test:
```bash
pytest tests/ -v --tb=short
```

Terraform validate:
```bash
cd infra
terraform init -backend=false
terraform validate
```

## CI Expectations

CI must pass before merge:
- Python lint + tests
- Terraform init/validate

If CI fails, fix root cause and add tests when behavior changes.

## Incident Fixing Guidance for Copilot CLI

When asked to fix a production incident in this repo:
1. Read all related files in app, tests, infra, workflows
2. Verify threshold consistency and health semantics
3. Implement minimal code + test updates
4. Run lint/tests/terraform validate
5. Prepare a PR-ready summary including rollback

When asked to review a PR:
1. Validate behavior against repository contracts above
2. Check for regressions and missing tests
3. Provide precise file-level findings and suggested fixes
4. Do not rename PRs or alter PR metadata

## Out of Scope Unless Explicitly Requested

- New features not tied to the incident
- Unrelated architecture refactors
- Changing monitoring strategy beyond the current demo scope
- Rewriting workflows that are not part of the requested fix

## Single-Source References

For deeper role instructions, keep aligned with:
- `AGENTS.md`
- `.github/agents/claude-investigator.md`
- `.github/agents/codex-fixer.md`
- `.github/agents/copilot-reviewer.md`
