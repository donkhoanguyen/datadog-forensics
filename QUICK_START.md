# Quick Start Guide

Get up and running in 5 minutes!

## Option 1: Local Development (Fastest)

### 1. Install Dependencies

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### 2. Set Up Environment

```bash
# Copy env file
cp .env.example .env

# Edit .env and add your GCP_PROJECT_ID
# For local dev, you can skip Datadog setup
```

### 3. Set Up GCP

```bash
# Authenticate with GCP
gcloud auth application-default login
```

### 4. Start Postgres (Docker)

```bash
docker run --name postgres-dev \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=decision_forensics \
  -p 5432:5432 \
  -d postgres:15-alpine
```

### 5. Run!

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Visit http://localhost:3000 🎉

---

## Option 2: Deploy to Production

### Frontend → Netlify

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo>
   git push -u origin main
   ```

2. **Deploy to Netlify**
   - Go to [netlify.com](https://netlify.com)
   - Click "Add new site" → "Import an existing project"
   - Connect GitHub repo
   - Settings:
     - Base directory: `frontend`
     - Build command: `npm run build`
     - Publish directory: `frontend/dist`
   - Add environment variable:
     - `VITE_API_URL` = (you'll add this after backend is deployed)

### Backend → Railway (Recommended)

1. **Go to Railway**
   - Visit [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"

2. **Configure**
   - Select your repo
   - Railway auto-detects Python
   - Add Postgres database: Click "+ New" → "Database" → "Add PostgreSQL"

3. **Set Environment Variables**
   - `DATABASE_URL` - Railway provides this automatically from Postgres addon
   - `GCP_PROJECT_ID` - Your GCP project ID
   - `GOOGLE_APPLICATION_CREDENTIALS` - Paste your service account JSON (or use gcloud auth)
   - `PORT` - Railway sets this automatically

4. **Deploy**
   - Railway will auto-deploy
   - Get your backend URL from Railway dashboard
   - Update Netlify `VITE_API_URL` with this URL

### Database

Railway automatically provides Postgres when you add the database addon. The `DATABASE_URL` is set automatically.

---

## What You Need

### Required
- ✅ GCP account with Vertex AI enabled
- ✅ GitHub account (for deployment)

### Optional (for full demo)
- ⚠️ Datadog account (14-day free trial)

---

## Next Steps

1. **Test locally first** - Make sure everything works
2. **Deploy backend** - Get it running on Railway
3. **Deploy frontend** - Connect it to your backend
4. **Set up Datadog** - For the full observability demo (see SETUP.md)

---

## Common Issues

**"Module not found" errors:**
- Make sure you're in a virtual environment
- Run `pip install -r requirements.txt` again

**"Database connection failed":**
- Check Postgres is running: `docker ps`
- Verify `DATABASE_URL` in `.env`

**"GCP authentication failed":**
- Run `gcloud auth application-default login`
- Or set `GOOGLE_APPLICATION_CREDENTIALS` env var

**Frontend can't connect to backend:**
- Check `VITE_API_URL` is set correctly
- Make sure backend is running and accessible
- Check CORS settings in backend

---

## Need Help?

See [SETUP.md](SETUP.md) for detailed instructions.

