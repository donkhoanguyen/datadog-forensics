# AI Decision Forensics

**Decision-first observability for AI systems making business-critical decisions**

## Overview

AI Decision Forensics is a hackathon project that treats business decisions (APPROVE/DENY) made by AI systems as first-class, structured, replayable objects. This enables auditability, replay, drift detection, and compliance narratives.

The demo domain is **loan approvals**, but the framework is generalizable to any high-stakes AI-driven decision.

## Architecture

```
User Input → Gemini (Vertex AI) → Structured Decision Object → Postgres DB → Datadog Trace → Frontend UI
```

## Features

1. **Decision Explorer** - List and filter decisions by outcome/policy version
2. **Decision Detail** - View decisive/non-decisive factors, confidence, policy info
3. **Replay** - Re-run decisions with older prompt/policy versions and compare results
4. **Decision Reason Drift** - Time series analysis of denial reasons over time

## Tech Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy, Pydantic
- **LLM**: Gemini 1.5 Pro via Vertex AI (structured outputs only)
- **Database**: Postgres
- **Observability**: Datadog APM, custom metrics, monitors
- **Frontend**: React 18, Vite, Recharts

## Prerequisites

1. Python 3.11+
2. Node.js 18+
3. Docker and Docker Compose
4. GCP account with Vertex AI enabled
5. Datadog account (14-day trial available)

## Setup

### 1. Environment Configuration

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Required variables:
- `GCP_PROJECT_ID` - Your GCP project ID
- `DD_API_KEY` - Your Datadog API key (optional for local dev)

### 2. GCP Authentication

Set up GCP credentials for Vertex AI:

```bash
gcloud auth application-default login
# Or set GOOGLE_APPLICATION_CREDENTIALS to a service account key file
```

### 3. Start Services

```bash
docker-compose up -d
```

This starts:
- Postgres database
- FastAPI backend (port 8000)
- React frontend (port 3000)
- Datadog agent (port 8126)

### 4. Initialize Database

```bash
# Database tables are auto-created on first startup
# Seed with historical data for demo:
python scripts/seed_data.py
```

### 5. Configure Datadog

See [datadog/setup.md](datadog/setup.md) for detailed instructions on:
- Importing the dashboard
- Creating detection rules/monitors
- Setting up incident management

## Usage

### Create a Decision

```bash
curl -X POST "http://localhost:8000/api/decisions" \
  -H "Content-Type: application/json" \
  -d '{
    "credit_score": 720,
    "debt_to_income": 0.46,
    "loan_amount": 50000,
    "loan_purpose": "home_improvement",
    "annual_income": 75000
  }' \
  -G --data-urlencode "policy_version=loan_policy_v3.2" \
  --data-urlencode "prompt_version=v3.2"
```

### List Decisions

```bash
curl "http://localhost:8000/api/decisions?outcome=DENY&limit=10"
```

### Replay a Decision

```bash
curl -X POST "http://localhost:8000/api/decisions/{decision_id}/replay?prompt_version=v3.1"
```

### Get Drift Analysis

```bash
curl "http://localhost:8000/api/drift?days=30"
```

### Generate Test Traffic

```bash
python scripts/traffic_generator.py 20 0.5
# Generates 20 decisions with 0.5s delay between requests
```

## Frontend

Access the UI at http://localhost:3000

- **Decisions** tab: Browse and filter decisions
- **Drift Analysis** tab: View time series charts of decision patterns

## Demo Flow (90 Seconds)

1. Show a denied loan in the UI
2. Click "View Details" to see why it was denied (decisive factors)
3. Click "Replay" with an older policy version (e.g., v3.1)
4. Observe if the outcome changes
5. Navigate to "Drift Analysis" to see denial reason distribution over time
6. Open Datadog dashboard to show traces, metrics, and any triggered incidents

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
ai-partner-catalyst-ggl/
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/      # API routes
│   │   ├── models/   # Pydantic schemas & SQLAlchemy models
│   │   └── services/ # Business logic
├── frontend/          # React application
│   └── src/
│       └── components/
├── datadog/           # Datadog configs
│   ├── dashboards/
│   └── monitors/
├── scripts/           # Utility scripts
└── docker-compose.yml
```

## Decision Schema

Every decision must conform to this exact JSON structure:

```json
{
  "decision_id": "uuid",
  "outcome": "APPROVE" | "DENY",
  "policy_version": "loan_policy_v3.2",
  "prompt_version": "v3.2",
  "model": "gemini-1.5-pro",
  "decisive_factors": {
    "credit_score": 720,
    "debt_to_income": 0.46
  },
  "non_decisive_factors": ["loan_purpose"],
  "confidence": 0.91,
  "timestamp": "ISO-8601"
}
```

## Datadog Integration

- **APM Traces**: One trace per decision with custom tags
- **Custom Metrics**: `decision.count`, `decision.confidence`, `decision.replay.count`
- **Monitors**: Error rate, denial spike, low confidence, latency SLO
- **Dashboard**: Application health + business metrics

See [datadog/setup.md](datadog/setup.md) for configuration details.

## License

[Add your license here]

## Status

**Hackathon prototype.**  
Focused on clarity, differentiation, and credibility.

