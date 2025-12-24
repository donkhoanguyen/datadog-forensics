# Setup Guide

This guide will help you set up and deploy the AI Decision Forensics application.

## Quick Start (Local Development)

### Prerequisites

1. **Python 3.11+** - [Download](https://www.python.org/downloads/)
2. **Node.js 18+** - [Download](https://nodejs.org/)
3. **PostgreSQL** - [Download](https://www.postgresql.org/download/) or use Docker
4. **GCP Account** with Vertex AI enabled
5. **Datadog Account** (optional for local dev, required for full demo)

### Step 1: Clone and Install Dependencies

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### Step 2: Set Up Environment Variables

Copy the example env file:

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```bash
# Database (local Postgres)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/decision_forensics

# GCP - REQUIRED
GCP_PROJECT_ID=your-gcp-project-id
GCP_LOCATION=us-central1
GEMINI_MODEL=gemini-1.5-pro

# Datadog - OPTIONAL for local dev
DATADOG_SERVICE_NAME=decision-forensics
DATADOG_ENV=development
DD_AGENT_HOST=localhost
DD_AGENT_PORT=8126

# Application
DEBUG=true
```

### Step 3: Set Up GCP Authentication

**Option A: Application Default Credentials (Recommended)**

```bash
gcloud auth application-default login
```

**Option B: Service Account Key**

1. Go to [GCP Console](https://console.cloud.google.com/)
2. Create a service account with "Vertex AI User" role
3. Download JSON key file
4. Set environment variable:

```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/your-key.json
```

### Step 4: Set Up Database

**Option A: Local Postgres**

```bash
# Create database
createdb decision_forensics

# Or using psql
psql -U postgres
CREATE DATABASE decision_forensics;
```

**Option B: Docker (Easiest)**

```bash
docker run --name postgres-dev \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=decision_forensics \
  -p 5432:5432 \
  -d postgres:15-alpine
```

### Step 5: Initialize Database

The database tables will be created automatically when you start the backend. To seed with demo data:

```bash
python scripts/seed_data.py
```

### Step 6: Run Locally

**Terminal 1 - Backend:**

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**

```bash
cd frontend
npm run dev
```

Visit:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Deployment Guide

### Frontend: Netlify

Netlify is perfect for the React frontend!

#### Step 1: Build Configuration

Create `netlify.toml` in the project root:

```toml
[build]
  base = "frontend"
  publish = "frontend/dist"
  command = "npm run build"

[build.environment]
  NODE_VERSION = "18"

[[redirects]]
  from = "/api/*"
  to = "https://your-backend-url.com/api/:splat"
  status = 200
  force = true
```

#### Step 2: Environment Variables in Netlify

In Netlify dashboard → Site settings → Environment variables, add:

```
VITE_API_URL=https://your-backend-url.com
```

#### Step 3: Deploy

**Option A: Git Integration (Recommended)**

1. Push your code to GitHub
2. Connect Netlify to your GitHub repo
3. Set build directory to `frontend`
4. Set publish directory to `frontend/dist`
5. Add environment variable `VITE_API_URL`
6. Deploy!

**Option B: Netlify CLI**

```bash
npm install -g netlify-cli
cd frontend
npm run build
netlify deploy --prod
```

---

### Backend: Deployment Options

Netlify **cannot** host the FastAPI backend. Choose one of these:

#### Option 1: Railway (Easiest) ⭐ Recommended

1. Go to [Railway.app](https://railway.app/)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub"
4. Select your repo
5. Railway auto-detects Python and installs dependencies
6. Add environment variables:
   - `DATABASE_URL` (Railway provides Postgres addon)
   - `GCP_PROJECT_ID`
   - `GOOGLE_APPLICATION_CREDENTIALS` (paste service account JSON)
   - Or use `gcloud auth` in build
7. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

**Railway automatically:**
- Provides Postgres database
- Handles HTTPS
- Gives you a public URL

#### Option 2: Render

1. Go to [Render.com](https://render.com/)
2. Create new "Web Service"
3. Connect GitHub repo
4. Settings:
   - Build command: `pip install -r backend/requirements.txt`
   - Start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Add Postgres database (separate service)

#### Option 3: Fly.io

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Launch (from project root)
fly launch
# Follow prompts, select backend directory when asked
```

#### Option 4: GCP Cloud Run (Best for GCP users)

```bash
# Build and deploy
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/decision-forensics
gcloud run deploy decision-forensics \
  --image gcr.io/YOUR_PROJECT_ID/decision-forensics \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

### Database: Production Options

#### Option 1: Railway Postgres (Easiest with Railway)

Railway provides Postgres as an addon - just click "Add Database" in your project.

#### Option 2: Supabase (Free tier available)

1. Go to [Supabase](https://supabase.com/)
2. Create project
3. Get connection string from Settings → Database
4. Use as `DATABASE_URL`

#### Option 3: Neon (Serverless Postgres)

1. Go to [Neon](https://neon.tech/)
2. Create project
3. Copy connection string
4. Use as `DATABASE_URL`

---

### Datadog Setup (Optional but Recommended)

#### Step 1: Get Datadog API Key

1. Sign up at [Datadog](https://www.datadoghq.com/) (14-day free trial)
2. Go to Organization Settings → API Keys
3. Create new API key

#### Step 2: Configure Backend

Add to your backend environment variables:

```bash
DD_API_KEY=your-api-key
DD_SITE=datadoghq.com  # or datadoghq.eu
```

#### Step 3: For Local Development

Install Datadog Agent locally or use Docker:

```bash
docker run -d --name datadog-agent \
  -e DD_API_KEY=your-api-key \
  -e DD_SITE=datadoghq.com \
  -e DD_APM_ENABLED=true \
  -e DD_APM_NON_LOCAL_TRAFFIC=true \
  -p 8126:8126 \
  gcr.io/datadoghq/agent:7
```

#### Step 4: For Production (Railway/Render/etc.)

**Railway:**
- Add `DD_API_KEY` environment variable
- Datadog agent not needed - use Datadog's APM library directly

**Render/Fly.io:**
- Add `DD_API_KEY` environment variable
- The `ddtrace` library will send traces directly to Datadog

#### Step 5: Import Dashboard and Monitors

See [datadog/setup.md](datadog/setup.md) for detailed instructions.

---

## Complete Deployment Checklist

### Frontend (Netlify)
- [ ] Code pushed to GitHub
- [ ] Netlify connected to repo
- [ ] Build directory: `frontend`
- [ ] Publish directory: `frontend/dist`
- [ ] Environment variable: `VITE_API_URL` = your backend URL
- [ ] Deploy successful

### Backend (Railway/Render/etc.)
- [ ] Code pushed to GitHub
- [ ] Service connected to repo
- [ ] Environment variables set:
  - [ ] `DATABASE_URL`
  - [ ] `GCP_PROJECT_ID`
  - [ ] `GOOGLE_APPLICATION_CREDENTIALS` (or GCP auth configured)
  - [ ] `DD_API_KEY` (optional)
- [ ] Database provisioned
- [ ] Service deployed and accessible
- [ ] Test API endpoint: `https://your-backend.com/health`

### Database
- [ ] Database created and accessible
- [ ] Connection string in `DATABASE_URL`
- [ ] Tables initialized (auto-created on first request)
- [ ] Seed data loaded (optional): `python scripts/seed_data.py`

### GCP/Vertex AI
- [ ] GCP project created
- [ ] Vertex AI API enabled
- [ ] Service account created with "Vertex AI User" role
- [ ] Credentials configured (ADC or service account key)

### Datadog (Optional)
- [ ] Account created
- [ ] API key obtained
- [ ] Dashboard imported
- [ ] Monitors created
- [ ] Traces flowing (check APM)

---

## Testing Your Deployment

### 1. Test Backend

```bash
curl https://your-backend-url.com/health
# Should return: {"status": "healthy"}
```

### 2. Test Frontend

Visit your Netlify URL - should load the React app.

### 3. Test Full Flow

```bash
# Create a decision
curl -X POST "https://your-backend-url.com/api/decisions" \
  -H "Content-Type: application/json" \
  -d '{
    "credit_score": 720,
    "debt_to_income": 0.46,
    "loan_amount": 50000,
    "loan_purpose": "home_improvement",
    "annual_income": 75000
  }'
```

### 4. Check Datadog

- Go to Datadog → APM → Services
- You should see "decision-forensics" service
- Traces should appear when you make requests

---

## Troubleshooting

### Backend won't start

- Check database connection: `DATABASE_URL` correct?
- Check GCP credentials: Can you access Vertex AI?
- Check logs: Look at Railway/Render logs

### Frontend can't connect to backend

- Check `VITE_API_URL` in Netlify environment variables
- Check CORS: Backend should allow your Netlify domain
- Check browser console for errors

### Gemini API errors

- Verify GCP project ID is correct
- Check Vertex AI API is enabled
- Verify credentials are set correctly
- Check GCP quotas/limits

### Database connection errors

- Verify `DATABASE_URL` format: `postgresql://user:pass@host:port/dbname`
- Check database is accessible from your backend host
- For Railway: Use the provided `DATABASE_URL` from the Postgres addon

### Datadog not showing traces

- Verify `DD_API_KEY` is set
- Check `ddtrace` is installed: `pip list | grep ddtrace`
- For local dev: Ensure Datadog agent is running
- For production: Check firewall/network allows outbound connections

---

## Quick Reference

**Local URLs:**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

**Production URLs:**
- Frontend: https://your-app.netlify.app
- Backend: https://your-backend.railway.app (or your provider)

**Important Files:**
- `.env` - Environment variables (local)
- `backend/app/config.py` - Configuration settings
- `frontend/vite.config.js` - Frontend build config
- `netlify.toml` - Netlify deployment config

