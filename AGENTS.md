# AGENTS.md — pagerduty-at-3am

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
| Agent | Role | Can write code? | Can open PRs? |
|---|---|---|---|
| claude-investigator | Diagnose + plan | No | No |
| codex-fixer | Implement fixes | Yes | Yes |
| copilot-reviewer | Review PRs | No | No (review only) |
