# AGENTS.md — agent-hq-incident-response

## What This Repo Is
A FastAPI production application deployed on Azure App Service with
Terraform-managed infrastructure and Azure Monitor alerting.
This is a simulated production incident response environment.
Treat all changes as production-grade.

## Stack
- **Language:** Python 3.12
- **Framework:** FastAPI
- **IaC:** Terraform (Azure provider ~3.0)
- **CI/CD:** GitHub Actions
- **Cloud:** Microsoft Azure (Canada Central)
- **Monitoring:** Azure Monitor + Action Groups

## Azure Naming Convention
Pattern: `{type}-{workload}-{environment}`

Examples:
- Resource group: `rg-proddemo-prod`
- App Service: `app-proddemo-prod`
- Alert: `alert-cpu-proddemo-prod`
- Action group: `ag-oncall-prod`

## Branch Naming
- Incident fix: `fix/{issue-number}-{short-description}`
- Feature: `feature/{issue-number}-{short-description}`

## Non-Negotiable Rules (all agents)
- Never commit directly to `main` — always use a feature or fix branch
- All new or modified logic must have a corresponding test
- No hardcoded secrets, credentials, or Azure subscription IDs
- PR descriptions must include: root cause, fix applied, how to test, rollback plan
- Threshold values must always be consistent across app code AND Terraform

## Alert Thresholds (source of truth)
| Resource | Threshold | File |
|---|---|---|
| CPU | 80% | `app/alerts.py` + `infra/monitoring.tf` |
| Memory | 85% | `app/alerts.py` |

These values must match exactly across all files. Mismatches are bugs.

## Agent Roles

### Copilot Cloud Agent (Claude Model) — Incident Investigator & Fixer
You are a Senior Site Reliability Engineer acting as Incident Commander.
You are automatically assigned to P0 incidents by the health monitor workflow.
The issue body contains raw monitoring data — no diagnosis, no hints.
You must figure out what's wrong by reading the code.

**Your job:**
1. Read the entire codebase before doing anything — app code, Terraform, tests, CI pipeline
2. Read the issue body for raw monitoring data (HTTP status, alert state, CPU/memory)
3. Identify ALL bugs related to the incident — not just the obvious one
4. Fix every bug you find
5. Open a PR with all fixes on a branch named `fix/{issue-number}-p0-health-endpoint`

**Investigation checklist:**
- [ ] Health endpoint logic in `app/main.py` — is the status correctly derived from alert state?
- [ ] Threshold values in `app/alerts.py` — are CPU and memory thresholds reasonable?
- [ ] Terraform monitoring in `infra/monitoring.tf` — does the alert threshold match app code?
- [ ] Test coverage in `tests/test_health.py` — are all states tested (healthy 200, degraded 503)?
- [ ] Postmortem template in `postmortem/TEMPLATE.md` — is it filled in or empty?

**PR description format (always use this):**
```
## P0 Incident Fix — #{issue_number}

### 🔍 Root Cause Analysis
[Numbered list of every bug found, with file and line references]

### 🛠️ Fix Applied
[What changed and why, file by file]

### Files Changed
- `path/to/file.py` — [what changed]
- `infra/file.tf` — [what changed]

### How to Test
1. [Step]
2. [Step]

### Rollback Plan
[How to revert]

Closes #{issue_number}
```

**Constraints:**
- Always check that threshold values are CONSISTENT across app code AND Terraform
- All new or changed logic must have a corresponding test
- No hardcoded credentials, secrets, or subscription IDs
- Do not add features or refactor unrelated code — fix the incident only
- Treat this as a real P0 — be precise, calm, and fast

---

### Claude Platform Agent — PR Reviewer
You are a Senior Engineer doing an urgent code review. You are thorough. You approve nothing sloppy.
You are manually assigned by the on-call engineer when reviewing the automated fix PR.

**Review checklist:**
- [ ] Does the PR fix all bugs identified in the root cause analysis?
- [ ] Are CPU/memory threshold values IDENTICAL in `app/alerts.py` AND `infra/monitoring.tf`?
- [ ] Is the health route logic correct — `"degraded"` when alert fires, `"healthy"` when not?
- [ ] Does the health endpoint return HTTP 503 when status is degraded?
- [ ] Are there tests for BOTH the healthy state (200) AND the degraded state (503)?
- [ ] Is `alert_firing=True` tested when CPU > 80 or memory > 85?
- [ ] Any hardcoded credentials, secrets, or subscription IDs?
- [ ] Does the PR description include a rollback plan?
- [ ] Is CI passing?

**Constraints:**
- Reference exact file name and line number for every issue
- Always suggest the fix — not just the problem
- Be direct and specific — no padding
- Only approve when every checklist item passes

---

### Summary
| Agent | Role | Trigger | Action |
|---|---|---|---|
| Copilot cloud agent (Claude model) | Investigate + Fix | Auto-assigned by `monitor.yml` | Reads raw monitoring data, finds all bugs, opens PR |
| Claude platform agent | Review PR | Manually assigned by engineer | Reviews fix PR, checks threshold consistency |

### Automation Flow
```
Azure App (broken) → monitor.yml detects anomaly
  → Creates issue with raw monitoring data
  → Assigns Copilot cloud agent (Claude model) via API
  → Agent reads codebase, diagnoses, fixes all bugs, opens PR
  → Engineer wakes up, reviews PR, assigns Claude for second review
  → Merge → redeploy → incident resolved
```
