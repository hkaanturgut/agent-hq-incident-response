# 🚨 agent-hq-incident-response

> It's 3am. Prod is down. The agents are already on it.

A live demo for **GitHub Copilot Dev Days Toronto 2026** showcasing fully automated AI incident response. A production bug fires Azure Monitor alerts → a health monitor detects the anomaly → a P0 GitHub issue is created → Copilot coding agent is assigned, diagnoses root cause, and opens a PR → Claude and Codex review in parallel → merge deploys the fix → service recovers. No humans paged.

---

## Table of Contents

1. [How the Demo Works](#how-the-demo-works)
2. [Architecture](#architecture)
3. [Prerequisites](#prerequisites)
4. [Step 1 — Fork and Clone](#step-1--fork-and-clone)
5. [Step 2 — Create an Azure Service Principal](#step-2--create-an-azure-service-principal)
6. [Step 3 — Configure GitHub Secrets](#step-3--configure-github-secrets)
7. [Step 4 — Get the COPILOT_OAUTH Token](#step-4--get-the-copilot_oauth-token)
8. [Step 5 — Create a GH_USER_PAT](#step-5--create-a-gh_user_pat)
9. [Step 6 — Create GitHub Issue Labels](#step-6--create-github-issue-labels)
10. [Step 7 — Enable Third-Party Agents (Claude & Codex)](#step-7--enable-third-party-agents-claude--codex)
11. [Step 8 — Deploy Infrastructure with Terraform](#step-8--deploy-infrastructure-with-terraform)
12. [Step 9 — Deploy the Application](#step-9--deploy-the-application)
13. [Step 10 — Verify the App is Running](#step-10--verify-the-app-is-running)
14. [Step 11 — Introduce the Demo Bug](#step-11--introduce-the-demo-bug)
15. [Step 12 — Run the Full Demo Loop](#step-12--run-the-full-demo-loop)
16. [Resetting the Demo](#resetting-the-demo)
17. [File Reference](#file-reference)
18. [Troubleshooting](#troubleshooting)

---

## How the Demo Works

| Step | Actor | What happens |
|------|-------|-------------|
| 1 | **Health Monitor** (`monitor.yml`) | Runs every 5 min, probes `/health`, detects `status=degraded + alert_firing=true` |
| 2 | **GitHub Actions** | Creates a `P0` issue with raw telemetry (CPU, memory, HTTP status, timestamp) |
| 3 | **GitHub Actions** | Assigns Copilot coding agent to the issue via GraphQL |
| 4 | **Copilot coding agent** | Reads the entire codebase, diagnoses root cause, fixes the bug, opens a PR |
| 5 | **GitHub Actions** | Waits for the PR to be ready, then tags `@claude[agent]` and `@codex[agent]` |
| 6 | **Claude + Codex** | Independently review the PR in parallel, post structured feedback with scores |
| 7 | **You** | Wake up, read reviews, merge the PR |
| 8 | **App Build & Deploy** (`ci.yml`) | Builds and deploys the fix to Azure App Service |
| 9 | **App** | CPU returns to normal → `/health` returns `healthy` → dashboard turns 🟢 |

The entire loop runs without human intervention from step 1 through step 6.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  GitHub Actions                                                   │
│                                                                   │
│  monitor.yml ──► Creates P0 Issue ──► Assigns Copilot Agent     │
│       │                                       │                   │
│       │                              Copilot opens fix PR         │
│       │                                       │                   │
│       └──────────────────────► Tags @claude[agent] + @codex      │
│                                               │                   │
│  ci.yml (on merge to main) ◄──────────────── │                   │
│       │                                                           │
└───────┼───────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────┐     ┌──────────────────────────────────┐
│  Azure App Service       │     │  Azure Monitor                   │
│  app-proddemo-prod       │     │  alert-cpu-proddemo-prod         │
│  /health → JSON status   │     │  Fires when ASP CPU > 80%        │
│  / → HTML dashboard      │     │  Notifies ag-oncall-prod         │
└─────────────────────────┘     └──────────────────────────────────┘

Azure Resources (all in rg-proddemo-prod, Canada Central):
  - Resource group:  rg-proddemo-prod
  - App Service Plan: asp-proddemo-prod (Linux B1)
  - App Service:      app-proddemo-prod (Python 3.12)
  - Action Group:     ag-oncall-prod
  - Metric Alert:     alert-cpu-proddemo-prod (CPU > 80% on serverfarm)

Terraform Remote State:
  - Storage account:  stpgdyprod3am (in rg-tfstate)
  - Container:        tfstate
  - Key:              agent-hq-incident-response.tfstate
```

---

## Prerequisites

Before you begin, you need:

- **Azure subscription** with permission to create resource groups, App Services, and monitor resources
- **Azure CLI** installed and logged in (`az login`)
- **Terraform** ≥ 1.5 installed (`brew install terraform` or [terraform.io](https://terraform.io))
- **GitHub CLI** installed (`brew install gh`) and authenticated (`gh auth login`)
- **GitHub organization** with GitHub Copilot Enterprise or Business license
  - Copilot coding agent must be enabled for your org
  - Third-party extensions (Claude, Codex) must be enabled (see Step 7)
- **Python 3.12** installed locally (for running tests)

---

## Step 1 — Fork and Clone

1. Fork this repo to your GitHub organization (not personal account — Copilot coding agent requires an org with Copilot license):

   ```
   https://github.com/deop-internal/agent-hq-incident-response/fork
   ```

2. Clone your fork:

   ```bash
   git clone https://github.com/YOUR_ORG/agent-hq-incident-response.git
   cd agent-hq-incident-response
   ```

3. Update the hardcoded values in the following files to match your own Azure resources (if deploying fresh — skip if reusing existing names):

   | File | Value to update |
   |------|----------------|
   | `infra/variables.tf` | `resource_group_name`, `workload`, `environment`, `location` |
   | `.github/workflows/ci.yml` | `--resource-group` and `--name` flags in the deploy step |
   | `.github/workflows/terraform.yml` | `TF_STATE_RG`, `TF_STATE_SA`, `TF_STATE_CONTAINER` env vars |
   | `.github/workflows/monitor.yml` | `HEALTH_URL` env var |

---

## Step 2 — Create an Azure Service Principal

The GitHub Actions workflows authenticate to Azure using a Service Principal. Create one with Contributor access on your subscription:

```bash
# Set your subscription ID
SUBSCRIPTION_ID=$(az account show --query id -o tsv)

# Create the Service Principal
az ad sp create-for-rbac \
  --name "sp-agent-hq-incident-response-cicd" \
  --role "Contributor" \
  --scopes "/subscriptions/$SUBSCRIPTION_ID" \
  --sdk-auth
```

**Save the full JSON output.** It looks like this:

```json
{
  "clientId":       "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "clientSecret":   "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "subscriptionId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "tenantId":       "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

You will need these four values as individual GitHub secrets in Step 3.

> **Note:** The SP needs `Contributor` on the subscription to create resource groups, App Service Plans, App Services, and Azure Monitor resources. If your org restricts subscription-level roles, you can scope it to the specific resource groups instead (`rg-proddemo-prod` and `rg-tfstate`).

---

## Step 3 — Configure GitHub Secrets

Go to your forked repo → **Settings → Secrets and variables → Actions → New repository secret**.

Create all of the following secrets:

### Azure credentials (from Step 2 SP output)

| Secret name | Value |
|-------------|-------|
| `AZURE_CLIENT_ID` | `clientId` from SP JSON |
| `AZURE_CLIENT_SECRET` | `clientSecret` from SP JSON |
| `AZURE_TENANT_ID` | `tenantId` from SP JSON |
| `AZURE_SUBSCRIPTION_ID` | `subscriptionId` from SP JSON |

### Copilot assignment token (Step 4 below)

| Secret name | Purpose |
|-------------|---------|
| `COPILOT_OAUTH` | OAuth token used to assign Copilot coding agent to issues via GraphQL |

### GitHub PAT for agent review mentions (Step 5 below)

| Secret name | Purpose |
|-------------|---------|
| `GH_USER_PAT` | Personal Access Token used to post `@claude[agent]` and `@codex[agent]` comments |

> **Why two GitHub tokens?** The built-in `GITHUB_TOKEN` cannot trigger platform agents like Claude and Codex — GitHub routes those mentions only when they come from a human user token. `GH_USER_PAT` is a classic PAT from a real user account. `COPILOT_OAUTH` is a separate Copilot-specific OAuth token required for the GraphQL mutation that assigns the coding agent.

---

## Step 4 — Get the COPILOT_OAUTH Token

This token is used by `monitor.yml` to assign the Copilot coding agent to issues via the GitHub GraphQL API. It requires the Copilot OAuth scope.

**How to obtain it:**

1. In your browser, go to:
   ```
   https://github.com/settings/tokens
   ```

2. Generate a **Classic Personal Access Token** with the following scopes:
   - `repo` (full control)
   - `read:org`

3. Then use the GitHub CLI to get an OAuth token specifically for the Copilot service. The token is obtained by authenticating via the Copilot OAuth app:

   ```bash
   gh auth token
   ```

   Alternatively, contact your GitHub account team — for Copilot Enterprise accounts, the token can be generated through the Copilot API OAuth flow at:
   ```
   https://github.com/login/oauth/authorize?client_id=<copilot_app_client_id>
   ```

4. Store the token as the `COPILOT_OAUTH` repository secret.

> **Important:** The GraphQL mutation in `monitor.yml` uses a hardcoded `BOT_ID` (`BOT_kgDOC9w8XQ`) which is the node ID of the Copilot SWE agent in the `deop-internal` organization. If you fork to a different org, you may need to find your org's Copilot bot node ID:
>
> ```bash
> gh api graphql -f query='{ user(login: "copilot-swe-agent") { id } }'
> ```
>
> Update the `BOT_ID` variable in `.github/workflows/monitor.yml` accordingly.

---

## Step 5 — Create a GH_USER_PAT

This PAT is used to post review request comments that tag `@claude[agent]` and `@codex[agent]`. It must be from a real user account (not a bot).

1. Go to: **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)**

2. Click **Generate new token (classic)**

3. Set expiration to your preference (90 days works for demos)

4. Select these scopes:
   - ✅ `repo` — Full control of private repositories
   - ✅ `write:discussion` — Read and write team discussions

5. Click **Generate token** and copy the value immediately

6. Add it as the `GH_USER_PAT` secret in your repository (Settings → Secrets → Actions)

---

## Step 6 — Create GitHub Issue Labels

The monitor workflow uses GitHub issue labels to find open P0 incidents. Create these two labels if they don't exist:

```bash
# Make sure you're in your repo directory with gh authenticated
gh label create "P0" --color "d93f0b" --description "Critical production incident"
gh label create "bug" --color "d73a4a" --description "Something isn't working"
```

Verify:
```bash
gh label list
```

---

## Step 7 — Enable Third-Party Agents (Claude & Codex)

Claude and Codex are third-party GitHub Copilot Extensions. They need to be enabled at the **organization level** before `@claude[agent]` and `@codex[agent]` mentions work in PRs.

### Enable Claude (by Anthropic)

1. Go to your GitHub organization → **Settings → Copilot → Extensions**
2. Search for **"Claude"** by Anthropic
3. Click **Enable** and grant access to the repositories where you'll run the demo
4. Confirm the extension is active

### Enable Codex (by OpenAI)

1. Same path: **Org Settings → Copilot → Extensions**
2. Search for **"Codex"** by OpenAI
3. Click **Enable** and grant repository access
4. Confirm the extension is active

### Verify both agents are working

After enabling, open any PR in your repo and post a comment:
```
@claude[agent] hello, are you there?
```

You should see Claude respond within 30–60 seconds. If it doesn't respond, the extension is not enabled or not installed correctly.

> **Note:** If your organization uses Copilot Business (not Enterprise), some third-party extensions may not be available. Check [GitHub's Copilot extension marketplace](https://github.com/marketplace?type=apps&copilot_app=true) for availability.

---

## Step 8 — Deploy Infrastructure with Terraform

The Terraform workflow handles everything automatically: it creates the Azure remote state storage, initializes the backend, imports any existing Azure resources, and applies the plan.

### Option A — Automatic via GitHub Actions (recommended)

1. Push any change to a file in `infra/` or trigger the workflow manually:

   ```
   GitHub → Actions → Terraform → Run workflow
   ```

2. The workflow will:
   - Create the `rg-tfstate` resource group and `stpgdyprod3am` storage account for remote state (if they don't exist)
   - Run `terraform init` with remote backend
   - Import any pre-existing Azure resources into state (first run only)
   - Run `terraform fmt`, `terraform validate`, `terraform plan`
   - On push to `main`: run `terraform apply` automatically

3. Monitor the run at:
   ```
   https://github.com/YOUR_ORG/agent-hq-incident-response/actions/workflows/terraform.yml
   ```

### Option B — Manual local apply

```bash
cd infra

# Set backend config
export ARM_CLIENT_ID="your-client-id"
export ARM_CLIENT_SECRET="your-client-secret"
export ARM_TENANT_ID="your-tenant-id"
export ARM_SUBSCRIPTION_ID="your-subscription-id"

# Init with remote state
terraform init \
  -backend-config="resource_group_name=rg-tfstate" \
  -backend-config="storage_account_name=stpgdyprod3am" \
  -backend-config="container_name=tfstate" \
  -backend-config="key=agent-hq-incident-response.tfstate"

# Plan and apply
terraform plan -out=tfplan
terraform apply tfplan
```

### What Terraform creates

| Resource | Name | SKU/Tier |
|----------|------|----------|
| Resource Group | `rg-proddemo-prod` | — |
| App Service Plan | `asp-proddemo-prod` | Linux B1 |
| Linux Web App | `app-proddemo-prod` | Python 3.12 |
| Monitor Action Group | `ag-oncall-prod` | — |
| Metric Alert | `alert-cpu-proddemo-prod` | CPU > 80% on App Service Plan |

> **Cost note:** The B1 App Service Plan costs approximately $13/month. Remember to `terraform destroy` when not in use.

---

## Step 9 — Deploy the Application

### Automatic (via GitHub Actions)

Any push to `main` triggers the **App Build & Deploy** workflow, which:
1. Runs lint (`flake8`) and tests (`pytest`)
2. Pre-installs Python dependencies in the runner (no Oryx build on Azure)
3. Zips the app and deploys via `az webapp deploy`

To trigger manually:
```
GitHub → Actions → App Build & Deploy → Run workflow
```

### Local deploy (for testing)

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
uvicorn app.main:app --reload
# App available at http://localhost:8000

# Run tests
PYTHONPATH=. pytest tests/ -v --tb=short

# Lint
pip install flake8
flake8 app/ tests/ --max-line-length=100 --ignore=E501
```

---

## Step 10 — Verify the App is Running

After deployment completes, verify the app is responding correctly:

```bash
# Status dashboard (HTML)
curl -s https://app-proddemo-prod.azurewebsites.net/ | head -20

# Health endpoint (JSON)
curl -s https://app-proddemo-prod.azurewebsites.net/health | jq .

# Ping
curl -s https://app-proddemo-prod.azurewebsites.net/ping
```

Expected response when healthy (real psutil metrics, low CPU):
```json
{
  "status": "healthy",
  "cpu_percent": 15.2,
  "memory_percent": 42.0,
  "alert_firing": false
}
```

Open the dashboard in a browser — it auto-refreshes every 5 seconds:
```
https://app-proddemo-prod.azurewebsites.net/
```

A 🟢 green card means the app is healthy. You're ready to introduce the bug.

---

## Step 11 — Introduce the Demo Bug

The demo requires a reproducible production bug that:
- Makes the `/health` endpoint report `degraded` + `alert_firing=true`
- Returns HTTP 503
- Is detectable by the health monitor
- Is fixable by Copilot coding agent by reading the code

The bug is a hardcoded CPU value that always exceeds the threshold (80%).

**Introduce the bug by editing `app/health.py`:**

Change this (the correct code):
```python
import psutil

def get_health_status() -> dict:
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    return {"cpu": cpu, "memory": memory}
```

To this (the buggy code):
```python
def get_health_status() -> dict:
    # BUG: hardcoded values simulate a stuck high-CPU condition
    return {"cpu": 95.0, "memory": 80.0}
```

Then commit and push to `main`:

```bash
git add app/health.py
git commit -m "chore: simulate bad deploy — hardcoded CPU spike"
git push origin main
```

Wait for the **App Build & Deploy** workflow to complete. Then verify the bug is live:

```bash
curl -s https://app-proddemo-prod.azurewebsites.net/health | jq .
```

Expected:
```json
{
  "status": "degraded",
  "cpu_percent": 95.0,
  "memory_percent": 80.0,
  "alert_firing": true
}
```

The dashboard will show 🔴 **DEGRADED — Incident Active**. The demo is primed.

---

## Step 12 — Run the Full Demo Loop

### Option A — Wait for the scheduled monitor (every 5 minutes)

The monitor runs on a cron schedule (`*/5 * * * *`). GitHub may throttle this on repos with low activity — actual run frequency can be every 15–60 minutes.

### Option B — Trigger the monitor manually (recommended for live demos)

```
GitHub → Actions → Health Monitor → Run workflow
```

Or via CLI:
```bash
gh workflow run monitor.yml
```

### What to watch

**Step 1 — Monitor detects anomaly (~1 min)**

Go to `Actions → Health Monitor` and watch the run. In the summary you'll see:
```
Status: degraded
Alert Firing: true
Anomaly Detected: true
Issue Created: #XX
```

**Step 2 — P0 issue created (~1 min after monitor)**

A new issue appears titled:
```
🚨 P0: Production service degraded — high CPU detected
```

With a full table of raw telemetry: timestamp, HTTP status, CPU, memory, raw JSON response.

**Step 3 — Copilot coding agent assigned (~30 seconds)**

The issue is automatically assigned to the Copilot coding agent via GraphQL. You'll see a "copilot-swe-agent" assignee appear on the issue.

**Step 4 — Copilot investigates and opens a PR (~5–15 minutes)**

The monitor workflow polls for a new PR from `app/copilot-swe-agent` every 30 seconds for up to 15 minutes. Copilot will:
- Read all app files, tests, and Terraform code
- Identify the hardcoded CPU bug in `app/health.py`
- Restore the correct `psutil` implementation
- Open a PR on a `fix/XX-...` branch with a complete description

**Step 5 — Claude and Codex review in parallel (~1–3 minutes each)**

Once the PR is ready, the monitor posts two comments:
- `@claude[agent]` — with a detailed review checklist
- `@codex[agent]` — with the same checklist and REVIEW_TEMPLATE.md format

Both agents independently review the PR and post structured feedback with scores (typically 8–10/10).

**Step 6 — Review and merge**

Read both review comments. If scores are high and checks pass, merge the PR:

```bash
gh pr merge --squash --auto
```

Or merge via the GitHub UI.

**Step 7 — Deployment and recovery (~2–3 minutes)**

Merging to `main` triggers **App Build & Deploy**. After it completes:

```bash
curl -s https://app-proddemo-prod.azurewebsites.net/health | jq .
```

Expected (healthy again):
```json
{
  "status": "healthy",
  "cpu_percent": 14.3,
  "memory_percent": 41.8,
  "alert_firing": false
}
```

Dashboard turns 🟢. Incident resolved.

---

## Resetting the Demo

To run the demo again:

1. **Close or delete** the previous P0 issue (the monitor deduplicates — it won't create a new issue while one is open)

2. **Re-introduce the bug** (see Step 11)

3. **Trigger the monitor** manually

That's it — the loop is fully repeatable.

---

## File Reference

### Application

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app — `/ping`, `/health`, `/` dashboard routes |
| `app/health.py` | CPU/memory sampling via `psutil` — **this is where the demo bug lives** |
| `app/alerts.py` | Threshold logic — CPU > 80% or memory > 85% fires alert |
| `app/config.py` | Environment variable config |
| `requirements.txt` | Python dependencies: FastAPI, uvicorn, gunicorn, psutil, pytest, httpx |

### Infrastructure

| File | Purpose |
|------|---------|
| `infra/main.tf` | Resource group, App Service Plan, Linux Web App, backend config |
| `infra/monitoring.tf` | Azure Monitor metric alert (CPU > 80% on serverfarm) + action group |
| `infra/variables.tf` | Input variables with defaults |
| `infra/outputs.tf` | App URL, resource group name, app service name |

### GitHub Actions Workflows

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `monitor.yml` | Schedule (5 min) + manual | Health probe → P0 issue → Copilot assignment → Claude+Codex review |
| `ci.yml` | Push to main/copilot/**, manual | Lint → test → deploy to Azure App Service |
| `terraform.yml` | Push/PR on `infra/**`, manual | Init → import → fmt → validate → plan → apply |
| `restore-pr-title.yml` | PR events | Prevents agents from renaming PRs |

### Agent Configuration

| File | Purpose |
|------|---------|
| `AGENTS.md` | Master agent roles, investigation checklist, PR description format |
| `CLAUDE.md` | Hard constraints and review checklist for Claude platform agent |
| `CODEX.md` | Hard constraints and review checklist for Codex agent |
| `.github/copilot-instructions.md` | Repo instructions read by Copilot coding agent |
| `.github/REVIEW_TEMPLATE.md` | Structured output format for PR review comments |
| `.github/PULL_REQUEST_TEMPLATE.md` | Required sections for every PR description |
| `.github/agents/claude-investigator.md` | Extended Claude agent role instructions |
| `.github/agents/codex-fixer.md` | Extended Codex agent role instructions |

### Issue Templates

| File | Purpose |
|------|---------|
| `.github/ISSUE_TEMPLATE/p0-incident.md` | Template for manually created P0 incidents |
| `.github/ISSUE_TEMPLATE/postmortem-request.md` | Template for postmortem requests |

---

## Troubleshooting

### Monitor runs but doesn't create an issue

**Check 1:** Is the app returning `degraded` + `alert_firing=true`?
```bash
curl -s https://app-proddemo-prod.azurewebsites.net/health | jq .
```
If `alert_firing` is `false`, the bug isn't introduced yet — go to Step 11.

**Check 2:** Is there already an open P0 issue?
```bash
gh issue list --label P0 --state open
```
If yes, close it before triggering the monitor again.

**Check 3:** Do the `P0` and `bug` labels exist?
```bash
gh label list | grep -E "P0|bug"
```
If not, run Step 6.

### Copilot is not assigned to the issue

The GraphQL mutation uses a hardcoded `BOT_ID`. If you forked to a different org, the bot ID may differ. Find your org's Copilot SWE agent node ID:

```bash
gh api graphql -f query='
{
  user(login: "copilot-swe-agent") {
    id
  }
}'
```

Update `BOT_ID` in `.github/workflows/monitor.yml` with the returned `id` value.

Also verify `COPILOT_OAUTH` secret is set and valid — the mutation requires this specific token, not `GITHUB_TOKEN`.

### Claude or Codex don't respond to mentions

1. Verify extensions are enabled in Org Settings → Copilot → Extensions
2. Verify `GH_USER_PAT` is a valid classic PAT with `repo` scope from a real user account (not a bot or machine account)
3. Check the monitor workflow run logs — the comment body is logged before posting
4. Try posting a manual `@claude[agent]` comment on any PR to test

### Deployment fails with "Oryx build timeout" or 504

The `SCM_DO_BUILD_DURING_DEPLOYMENT=false` setting in `infra/main.tf` disables Oryx. If you see build timeouts, verify this app setting is applied:

```bash
az webapp config appsettings list \
  --resource-group rg-proddemo-prod \
  --name app-proddemo-prod \
  --query "[?name=='SCM_DO_BUILD_DURING_DEPLOYMENT'].value" \
  -o tsv
```

Should return `false`. If not, re-run the Terraform workflow.

### App returns 500 after deployment

Check startup logs:
```bash
az webapp log tail \
  --resource-group rg-proddemo-prod \
  --name app-proddemo-prod
```

Common cause: `PYTHONPATH` not set. The app expects packages in `.python_packages/lib/site-packages`. Verify the app setting:

```bash
az webapp config appsettings list \
  --resource-group rg-proddemo-prod \
  --name app-proddemo-prod \
  --query "[?name=='PYTHONPATH'].value" \
  -o tsv
```

### Terraform apply fails with metric not found

Ensure `infra/monitoring.tf` uses the correct metric scope:
- Scope must be the **App Service Plan** (serverfarms), not the App Service (sites)
- `metric_namespace = "Microsoft.Web/serverfarms"`
- `metric_name = "CpuPercentage"`

### Monitor runs infrequently (less than every 5 minutes)

GitHub throttles `schedule` triggers on repos with low activity. For live demos, always use **manual trigger**:

```bash
gh workflow run monitor.yml
```

---

## Speaker

**Kaan Turgut** — Lead Cloud & DevOps Engineer
- GitHub: [@hkaanturgut](https://github.com/hkaanturgut)
- LinkedIn: [hasan-kaan-turgut](https://linkedin.com/in/hasan-kaan-turgut)
