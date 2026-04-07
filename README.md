# 🚨 pagerduty-at-3am

> It's 3am. Prod is down. The agents are already on it.

This repo is a live demo for **GitHub Copilot Dev Days Toronto 2026**, showcasing
automated incident response with GitHub Copilot cloud agent.

## The Demo

A FastAPI app deployed on Azure has production bugs introduced by a bad deploy.
Instead of waking up the engineering team at 3am, our automated health monitor
detects the anomaly, creates a P0 issue with raw monitoring data, and assigns
Copilot cloud agent (Claude model) to investigate and fix — autonomously.

| Step | Who | What |
|------|-----|------|
| 1 | **Health Monitor** | Probes `/health` every 5 min, detects anomaly, creates P0 issue with raw data |
| 2 | **Copilot cloud agent** | Auto-assigned, reads codebase, diagnoses root cause, fixes all bugs, opens PR |
| 3 | **You** (wake up) | Review PR, assign Claude platform agent for parallel code review |
| 4 | **Claude** | Reviews the fix PR — checks threshold consistency, test coverage, rollback plan |
| 5 | **You** | Merge → redeploy → incident resolved before first coffee |

## The Bugs (Intentional)

This repo contains 5 deliberate bugs. They are the demo.

| # | File | Bug |
|---|---|---|
| 1 | `app/main.py` | Health status logic is inverted |
| 2 | `app/alerts.py` | CPU/memory thresholds set to 8 instead of 80/85 |
| 3 | `infra/monitoring.tf` | Azure Monitor threshold set to 5 instead of 80 |
| 4 | `tests/test_health.py` | Missing degraded state test |
| 5 | `postmortem/TEMPLATE.md` | Empty — no postmortem process exists |

## Stack

- Python 3.12 + FastAPI
- Terraform (Azure provider)
- GitHub Actions CI
- Microsoft Azure (Canada Central)
- GitHub Copilot cloud agent + Claude platform agent

## How It Works

The health monitor workflow (`monitor.yml`) runs every 5 minutes. When it detects
an anomaly — like the `/health` endpoint reporting "healthy" while alerts are firing —
it creates a P0 issue with raw monitoring data and assigns Copilot cloud agent
(Claude model) via the GitHub REST API. The agent investigates autonomously: reads
the entire codebase, identifies all bugs, and opens a PR with fixes. All agent
behavior is defined in `AGENTS.md`.

## Fork This

Everything you need to run this demo yourself:
- `AGENTS.md` — agent roles, rules, investigation checklists, output formats
- `.github/workflows/monitor.yml` — automated health monitor + agent assignment
- `.github/workflows/ci.yml` — CI pipeline (lint + test + terraform validate)
- `.github/ISSUE_TEMPLATE/` — P0 incident and postmortem request templates

## Speaker

**Kaan Turgut** — Lead Cloud & DevOps Engineer
- GitHub: [@hkaanturgut](https://github.com/hkaanturgut)
- LinkedIn: [hasan-kaan-turgut](https://linkedin.com/in/hasan-kaan-turgut)
