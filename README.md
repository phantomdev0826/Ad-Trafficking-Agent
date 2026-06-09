<div align="center">

# Conductor

**Two-phase AI agent for end-to-end ad-trafficking automation. Monitors a dedicated Gmail inbox for insertion-order emails, validates campaigns against the order-management system, generates standardized trafficking sheets, and pushes the result to the ad server — with a human-in-the-loop approval gate between planning and execution. A four-hour manual workflow collapses to one approval click.**

[![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Vertex AI](https://img.shields.io/badge/Vertex%20AI-Agent%20Engine-4285F4?logo=googlecloud&logoColor=white)](https://cloud.google.com/vertex-ai)
[![Cloud Functions](https://img.shields.io/badge/Cloud%20Functions-Gen%202-4285F4?logo=googlecloud&logoColor=white)](https://cloud.google.com/functions)
[![Pub/Sub](https://img.shields.io/badge/Pub%2FSub-event--driven-4285F4?logo=googlecloud&logoColor=white)](https://cloud.google.com/pubsub)
[![Gmail API](https://img.shields.io/badge/Gmail-Watch%20+%20Push-EA4335?logo=gmail&logoColor=white)](https://developers.google.com/gmail/api)
[![Google Ad Manager](https://img.shields.io/badge/Google%20Ad%20Manager-v202502-34A853?logo=googleads&logoColor=white)](https://developers.google.com/ad-manager)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Repository Layout](#repository-layout)
- [Email Subject Rules](#email-subject-rules)
- [Installation](#installation)
- [Usage](#usage)
- [Design Notes](#design-notes)
- [Author](#author)
- [License](#license)

## Overview

Trafficking specialists at a media agency previously had to: open an IO email, copy line items into a spreadsheet, look up the campaign in the order-management system to confirm budget and dates, build a trafficking sheet by hand, and finally type the same data into the ad server to create orders, line items, and creatives. Per IO: about three to four hours, mostly typing and cross-checking.

Conductor automates the typing and the cross-checking, keeps the human in charge of the *approval*, and audits everything.

```
1. Specialist forwards IO email (xls/xlsx attachment) to the monitored inbox.

2. PLANNER agent runs:
     Tool A  validates the email, extracts the attachment
     Tool B  validates the campaign in the OMS (budget, dates, advertiser)
     Tool C  generates a standardized trafficking sheet

3. Conductor emails the specialist back with the planned actions + sheet.

4. Specialist replies "approved" (or sends corrections).

5. EXECUTOR agent runs:
     Tool D  pushes orders / line items / creatives to the ad server

6. Confirmation email closes the loop with the resource IDs that were created.
```

## Features

- **Two-phase agent with HITL gate** — Planner proposes; Executor only fires after a specialist explicitly replies "approved." The LLM never autonomously hits the ad server.
- **Vertex AI Agent Engine orchestration** — managed reasoning-engine hosting, native Gemini tool-calling, identical code path local vs deployed.
- **Event-driven inbox** — Gmail Watch API publishes to Pub/Sub; a Cloud Function fans out to the agent — sub-second reaction without polling.
- **OMS validation** — campaign existence, budget headroom, date alignment all checked against Boostr before the trafficking sheet is generated.
- **Standardized sheet generation** — pandas + openpyxl emit a canonical layout the trafficking team already trusts.
- **Idempotent processing** — keyed by `message_id + attachment_hash`; re-processing the same email is a no-op.
- **Secrets via Secret Manager** — all credentials (Gmail OAuth, Boostr JWT, Ad Manager service account) live in GCP Secret Manager, never in code or env.

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/screenshots/workflow.png"  alt="Five-lane workflow: Inbox → Planner → HITL → Executor → Ad server, with steps in each lane"></td>
<td width="50%"><img src="docs/screenshots/planner.png"   alt="Planner phase — execution trace span waterfall, tool I/O, outbound approval email"></td>
</tr>
<tr>
<td><img src="docs/screenshots/approval.png"  alt="Approval email — Gmail-style view with planned actions table, attachment, three reply options"></td>
<td><img src="docs/screenshots/executor.png"  alt="Executor phase — created Order / Line items / Creatives in Google Ad Manager, confirmation email, audit trail"></td>
</tr>
<tr>
<td><img src="docs/screenshots/sheet.png"     alt="Generated trafficking sheet — Excel-style workbook with order summary, line items, totals, PAUSED status"></td>
<td></td>
</tr>
</table>

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     AD-TRAFFICKING WORKFLOW                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│   Specialist  ──email──▶  Gmail Watch ──▶  Pub/Sub ──▶  Cloud     │
│                                                          Function │
│                                                              │    │
│                                                              ▼    │
│                                                ┌───────────────┐  │
│                                                │ PLANNER AGENT │  │
│                                                │  Tool A · B · C│  │
│                                                └───────┬───────┘  │
│                                                        │           │
│                                                        ▼           │
│                                        approval email + sheet      │
│                                                        │           │
│                                  (specialist replies "approved")   │
│                                                        │           │
│                                                        ▼           │
│                                                ┌───────────────┐  │
│                                                │EXECUTOR AGENT │  │
│                                                │   Tool D      │  │
│                                                └───────┬───────┘  │
│                                                        │           │
│                                                        ▼           │
│                                              Google Ad Manager     │
│                                              (orders / line items  │
│                                               / creatives created) │
│                                                                    │
└──────────────────────────────────────────────────────────────────┘
```

Built as a planner → human approval → executor pattern on Vertex AI Agent Engine. The two phases are deliberately split so that an LLM never autonomously hits the ad server — every push is bounded by a specialist's approval reply.

## Tech Stack

| Layer | Technology |
|---|---|
| Agent orchestration | Google Vertex AI Agent Engine (`reasoningEngines`) |
| Serverless triggers | Google Cloud Functions (2nd gen) |
| Messaging | Google Pub/Sub (Gmail Watch push topic) |
| State + artifacts | Google Cloud Storage |
| Secrets | Google Secret Manager |
| Email I/O | Gmail API (Watch + history-list) |
| Ad server | Google Ad Manager API (`googleads` v202502) |
| OMS | Boostr API (REST, JWT) |
| Excel parsing | pandas + openpyxl |
| Language / runtime | Python 3.13 |

## Repository Layout

```
adk_sequential_agent.py     Main orchestrator (Planner + Executor agents,
                              tool definitions, Vertex AI reasoning-engine entry).
auto_processor.py           Standalone processor for backfill / replay runs.
deploy_agent.py             Deploys the reasoning engine to Vertex AI.
cleanup_agents.py           Tears down old reasoning-engine resources.
poll_emails.py              Manual Gmail polling (dev / debug).
send_approval.py            Standalone approval-email sender.
setup_auto_trigger.py       Wires Gmail Watch + Pub/Sub + Cloud Function.
setup_gmail_watch.py        Refreshes Gmail Watch (7-day expiry).

cloud_function/
    main.py                 Pub/Sub-triggered Cloud Function entry.
    requirements.txt        Cloud Function dependencies.

src/
    services/
        boostr_service.py   Boostr OMS integration (campaign lookup + validation).
        email_service.py    Gmail API wrapper (read, send, reply, attachment IO).
        gam_service.py      Google Ad Manager wrapper (orders / line items /
                              creatives).
        sheet_service.py    Trafficking-sheet generator (pandas / openpyxl).
    utils/
        parser.py           Excel + line-mapping parsing utilities.
        secret_manager.py   GCP Secret Manager client.

test_*.py                   Test scripts (e2e, OMS lookup/validation/failure,
                              agent cloud, agent demo).
```

## Email Subject Rules

The Planner gates validation on the email subject so an operator can opt-in to faster runs against pre-validated campaigns.

| Subject | OMS validation | Ad-server validation | Use case |
|---|---|---|---|
| `IO_TAGS` | skipped | skipped | Quick processing for already-validated IOs. |
| `IO_TAGS_FILE` | required | required | Full validation against OMS and ad server. |

Any other subject is ignored.

## Installation

### Prerequisites

- Google Cloud project with billing enabled
- Python 3.13+
- `gcloud` CLI installed and authenticated
- A dedicated Gmail account for IO monitoring (with Gmail Watch enabled)
- Boostr API token
- Google Ad Manager service-account credentials

### Required secrets (Google Secret Manager)

| Secret name | Content |
|---|---|
| `gmail-token` | Gmail OAuth `token.json` |
| `gmail-credentials` | Gmail OAuth `credentials.json` |
| `boostr-api-key` | Boostr API JWT |
| `googleads-yaml` | `googleads.yaml` configuration |
| `googleads-key` | Ad-server service-account JSON key |

### Install

```bash
git clone https://github.com/vltech55/Ad-Trafficking-Agent.git
cd Ad-Trafficking-Agent
pip install -r requirements.txt
```

### Deploy

```bash
# Set up Gmail Watch -> Pub/Sub -> Cloud Function
python setup_auto_trigger.py

# Deploy the Vertex AI reasoning engine
python deploy_agent.py
```

Both scripts read configuration from environment variables and Secret Manager — see `setup_auto_trigger.py` and `deploy_agent.py` for the full list.

## Usage

### Python SDK

```python
import vertexai
from vertexai.preview import reasoning_engines

vertexai.init(project="your-project", location="us-central1")
agent = reasoning_engines.ReasoningEngine("your-agent-resource-id")

# Full workflow (planner -> wait for approval -> executor) — prototype mode.
response = agent.query()

# Planner phase only: validates inputs, generates sheet, sends approval email.
response = agent.query(mode="planner")

# Executor phase only: assumes approval is already in; pushes to ad server.
response = agent.query(mode="executor", operative_id="123456")
```

### Email workflow (production)

1. Send email to the monitored inbox with subject `IO_TAGS` or `IO_TAGS_FILE` and an `.xls` / `.xlsx` attachment.
2. Wait for the approval email.
3. Reply `approved` (case-insensitive) to trigger the executor.
4. Confirmation email closes the loop with created resource IDs.

## Design Notes

- **Why a two-phase agent?** The ad server is the side-effect surface — anything created there is real money and visible to advertisers. Splitting the workflow into a planner that *proposes* and an executor that *acts only after a human says yes* keeps the LLM useful without ever letting it touch the ad server unsupervised.
- **Why Vertex AI Agent Engine?** Managed reasoning-engine hosting, native Gemini tool-calling, and a clean separation between agent definition and infrastructure. The same code runs locally for dev and as a deployed engine in prod.
- **Why Gmail Watch + Pub/Sub?** Gmail's Watch API sends a Pub/Sub message on inbox changes. Combined with a Cloud Function, the agent reacts within seconds without polling the API.
- **Idempotency.** Each IO is keyed by message-ID + attachment-hash; re-processing the same email is a no-op.

## Author

**Vlad L.** — independent senior engineer specializing in production-grade LLM systems (RAG, agents, gateways, multi-tenant SaaS).

[![GitHub](https://img.shields.io/badge/GitHub-vltech55-181717?logo=github)](https://github.com/vltech55)

## License

[MIT](LICENSE) © Vlad L.
