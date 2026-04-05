# 🚨 pagerduty-at-3am

> It's 3am. Prod is down. The agents are already on it.

This repo is a live demo for **GitHub Copilot Dev Days Toronto 2026**, showcasing
**GitHub Agent HQ** with Claude, Codex, and Copilot working together as an
autonomous incident response team.

## The Demo

A FastAPI app deployed on Azure has 5 production bugs causing a P0 incident.
Instead of waking up the engineering team at 3am, we assign the incident to a
fleet of AI agents via GitHub Agent HQ:

| Agent | Role |
|---|---|
| **Claude** | On-call investigator — diagnoses root cause, produces remediation plan |
| **Codex** | On-call engineer — implements the approved fix, opens the PR |
| **Copilot** | Grumpy senior reviewer — reviews the PR, catches what others missed |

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
- GitHub Agent HQ (Claude + Codex + Copilot)

## How It Works

All three platform agents read `AGENTS.md` — a single markdown file that defines
roles, rules, output formats, and constraints for the entire repo. No plugins,
no config files, no custom tooling. Just markdown.

## Fork This

Everything you need to run this demo yourself:
- `AGENTS.md` — repo-level agent rules (roles, constraints, output formats)
- `.github/workflows/ci.yml` — CI pipeline
- `.github/ISSUE_TEMPLATE/` — P0 incident and postmortem request templates

## Speaker

**Kaan Turgut** — Lead Cloud & DevOps Engineer
- GitHub: [@hkaanturgut](https://github.com/hkaanturgut)
- LinkedIn: [hasan-kaan-turgut](https://linkedin.com/in/hasan-kaan-turgut)
