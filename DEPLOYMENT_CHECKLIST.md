# Deployment Checklist

Use this checklist to ensure everything is set up correctly.

## Pre-Deployment

### GCP Setup
- [ ] GCP account created
- [ ] Project created
- [ ] Vertex AI API enabled
- [ ] Service account created with "Vertex AI User" role
- [ ] Service account key downloaded (JSON file)
- [ ] OR: `gcloud auth application-default login` configured

### Code Preparation
- [ ] Code pushed to GitHub
- [ ] `.env.example` exists (don't commit `.env`)
- [ ] All tests pass locally

## Backend Deployment (Railway Recommended)

### Railway Setup
- [ ] Account created at [railway.app](https://railway.app)
- [ ] GitHub connected
- [ ] New project created
- [ ] Repository connected

### Database
- [ ] PostgreSQL addon added to Railway project
- [ ] `DATABASE_URL` automatically set by Railway

### Environment Variables
- [ ] `GCP_PROJECT_ID` = your GCP project ID
- [ ] `GOOGLE_APPLICATION_CREDENTIALS` = service account JSON (paste entire JSON)
- [ ] OR: GCP auth configured via Railway build
- [ ] `DD_API_KEY` = your Datadog API key (optional)
- [ ] `DATADOG_ENV` = production
- [ ] `ALLOWED_ORIGINS` = your Netlify URL (comma-separated if multiple)

### Deployment
- [ ] Backend deployed successfully
- [ ] Health check passes: `https://your-backend.railway.app/health`
- [ ] API docs accessible: `https://your-backend.railway.app/docs`
- [ ] Test decision creation works

## Frontend Deployment (Netlify)

### Netlify Setup
- [ ] Account created at [netlify.com](https://netlify.com)
- [ ] GitHub connected
- [ ] New site created from GitHub repo

### Build Settings
- [ ] Base directory: `frontend`
- [ ] Build command: `npm run build`
- [ ] Publish directory: `frontend/dist`
- [ ] Node version: 18

### Environment Variables
- [ ] `VITE_API_URL` = your Railway backend URL (e.g., `https://your-app.railway.app`)

### Deployment
- [ ] Frontend deployed successfully
- [ ] Site accessible at Netlify URL
- [ ] Frontend can make API calls to backend
- [ ] CORS working (no errors in browser console)

## Datadog Setup (Optional)

### Account
- [ ] Datadog account created
- [ ] API key obtained
- [ ] Application key obtained (for dashboard import)

### Configuration
- [ ] `DD_API_KEY` set in backend environment
- [ ] Dashboard imported (see `datadog/setup.md`)
- [ ] Monitors created (see `datadog/setup.md`)

### Verification
- [ ] Traces appearing in Datadog APM
- [ ] Custom metrics visible (`decision.count`, `decision.confidence`)
- [ ] Dashboard showing data

## Testing

### Backend Tests
- [ ] Health endpoint: `GET /health`
- [ ] Create decision: `POST /api/decisions`
- [ ] List decisions: `GET /api/decisions`
- [ ] Get decision: `GET /api/decisions/{id}`
- [ ] Replay decision: `POST /api/decisions/{id}/replay`
- [ ] Drift analysis: `GET /api/drift`

### Frontend Tests
- [ ] Page loads without errors
- [ ] Decision list displays
- [ ] Can view decision details
- [ ] Can replay a decision
- [ ] Drift chart displays data
- [ ] No CORS errors in console

### Integration Tests
- [ ] Create decision from frontend
- [ ] View decision details
- [ ] Replay works end-to-end
- [ ] Drift chart shows data

## Post-Deployment

### Monitoring
- [ ] Datadog dashboard configured
- [ ] Alerts/monitors set up
- [ ] Logs accessible

### Documentation
- [ ] README updated with production URLs
- [ ] API documentation accessible
- [ ] Demo flow documented

## Troubleshooting

### Backend Issues
- Check Railway logs: Railway dashboard → Deployments → View logs
- Verify environment variables are set correctly
- Test database connection
- Verify GCP credentials

### Frontend Issues
- Check Netlify build logs
- Verify `VITE_API_URL` is set
- Check browser console for errors
- Verify CORS is configured

### Database Issues
- Verify `DATABASE_URL` format
- Check database is accessible
- Run migrations if needed

### Datadog Issues
- Verify `DD_API_KEY` is set
- Check network connectivity
- Verify service name matches

## Quick Commands

```bash
# Test backend health
curl https://your-backend.railway.app/health

# Test decision creation
curl -X POST "https://your-backend.railway.app/api/decisions" \
  -H "Content-Type: application/json" \
  -d '{"credit_score": 720, "debt_to_income": 0.46, "loan_amount": 50000}'

# Check frontend
open https://your-app.netlify.app
```

