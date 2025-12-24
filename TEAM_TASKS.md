# Team Task Breakdown - AI Decision Forensics

This document provides detailed, person-specific tasks for each team member. Use this to create dedicated chats for each person.

---

## 👨‍💻 Person 1: Backend/DevOps Lead

### Your Mission
Get the backend API running, deployed, and integrated with GCP Vertex AI and Datadog. You're the foundation - everything else depends on your work.

### Prerequisites Checklist
- [ ] Python 3.11+ installed
- [ ] GCP account created
- [ ] GitHub account
- [ ] Railway account (or Render/Fly.io)
- [ ] Postgres database access (Railway provides this)

---

### Phase 1: Local Setup & Testing (Day 1, 2-3 hours)

#### Task 1.1: Environment Setup
```bash
# 1. Clone/navigate to project
cd backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy and configure .env
cp ../.env.example ../.env
# Edit .env with your values:
# - GCP_PROJECT_ID
# - DATABASE_URL (local Postgres or Railway)
```

**Deliverable:** Backend runs locally without errors

#### Task 1.2: GCP Authentication
```bash
# Option A: Application Default Credentials (Recommended)
gcloud auth application-default login

# Option B: Service Account Key
# 1. Go to GCP Console → IAM & Admin → Service Accounts
# 2. Create service account with "Vertex AI User" role
# 3. Download JSON key
# 4. Set: export GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

**Test:** Run a simple Python script to verify GCP access
```python
from google.cloud import aiplatform
aiplatform.init(project="your-project-id", location="us-central1")
print("GCP connection successful!")
```

**Deliverable:** Can authenticate with GCP

#### Task 1.3: Database Setup
```bash
# Option A: Local Postgres
createdb decision_forensics
# Or using Docker:
docker run --name postgres-dev -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=decision_forensics -p 5432:5432 -d postgres:15-alpine

# Option B: Railway Postgres (if already deployed)
# Railway provides DATABASE_URL automatically
```

**Test:** Verify connection
```bash
# Update .env with DATABASE_URL
# Run backend - tables should auto-create
uvicorn app.main:app --reload
# Check http://localhost:8000/health
```

**Deliverable:** Database connected, tables created

#### Task 1.4: Test All API Endpoints
```bash
# Start backend
uvicorn app.main:app --reload

# Test endpoints:
# 1. Health check
curl http://localhost:8000/health

# 2. Create decision
curl -X POST "http://localhost:8000/api/decisions" \
  -H "Content-Type: application/json" \
  -d '{
    "credit_score": 720,
    "debt_to_income": 0.46,
    "loan_amount": 50000,
    "loan_purpose": "home_improvement",
    "annual_income": 75000
  }'

# 3. List decisions
curl "http://localhost:8000/api/decisions"

# 4. Get decision detail
curl "http://localhost:8000/api/decisions/{decision_id}"

# 5. Replay decision
curl -X POST "http://localhost:8000/api/decisions/{decision_id}/replay?prompt_version=v3.1"

# 6. Get drift
curl "http://localhost:8000/api/drift?days=30"
```

**Deliverable:** All endpoints return expected responses

#### Task 1.5: Fix Any Bugs
- [ ] Check for import errors
- [ ] Verify Gemini API calls work
- [ ] Test error handling
- [ ] Check database queries
- [ ] Verify CORS settings

**Deliverable:** Backend is bug-free locally

---

### Phase 2: GCP Vertex AI Integration (Day 1, 1-2 hours)

#### Task 2.1: Enable Vertex AI API
```bash
# In GCP Console:
# 1. Go to APIs & Services → Enable APIs
# 2. Search "Vertex AI API"
# 3. Click Enable
```

**Deliverable:** Vertex AI API enabled

#### Task 2.2: Test Gemini Integration
```python
# Test in Python shell
from app.services.gemini_service import GeminiService

service = GeminiService()
loan_input = {
    "credit_score": 720,
    "debt_to_income": 0.46,
    "loan_amount": 50000,
    "loan_purpose": "home_improvement",
    "annual_income": 75000
}

decision = service.make_decision(loan_input)
print(decision)
```

**Deliverable:** Can successfully call Gemini and get structured JSON

#### Task 2.3: Verify Schema Validation
- [ ] Test with valid inputs
- [ ] Test with invalid inputs
- [ ] Verify retry logic works
- [ ] Check error messages are clear

**Deliverable:** Schema validation working correctly

---

### Phase 3: Datadog APM Setup (Day 1-2, 1-2 hours)

#### Task 3.1: Datadog Account Setup
- [ ] Sign up for Datadog (14-day free trial)
- [ ] Get API key from Organization Settings
- [ ] Note your Datadog site (datadoghq.com or datadoghq.eu)

#### Task 3.2: Local Datadog Agent (Optional for Testing)
```bash
# Run Datadog agent locally for testing
docker run -d --name datadog-agent \
  -e DD_API_KEY=your-api-key \
  -e DD_SITE=datadoghq.com \
  -e DD_APM_ENABLED=true \
  -e DD_APM_NON_LOCAL_TRAFFIC=true \
  -p 8126:8126 \
  gcr.io/datadoghq/agent:7
```

#### Task 3.3: Verify APM Integration
- [ ] Add `DD_API_KEY` to `.env`
- [ ] Start backend
- [ ] Make a few API calls
- [ ] Check Datadog APM → Services → decision-forensics
- [ ] Verify traces appear

**Deliverable:** Traces visible in Datadog

#### Task 3.4: Verify Custom Metrics
- [ ] Check `decision.count` metric appears
- [ ] Check `decision.confidence` metric appears
- [ ] Verify tags are attached (outcome, policy_version, etc.)

**Deliverable:** Custom metrics flowing to Datadog

---

### Phase 4: Backend Deployment (Day 1-2, 2-3 hours)

#### Task 4.1: Railway Setup (Recommended)
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. New Project → Deploy from GitHub repo
4. Select your repository

#### Task 4.2: Configure Railway
- [ ] Add Postgres database addon (Railway → + New → Database → PostgreSQL)
- [ ] Note the `DATABASE_URL` (auto-provided)
- [ ] Set environment variables:
  - `DATABASE_URL` (auto-set by Railway)
  - `GCP_PROJECT_ID`
  - `GOOGLE_APPLICATION_CREDENTIALS` (paste entire service account JSON)
  - `DD_API_KEY`
  - `DATADOG_ENV=production`
  - `ALLOWED_ORIGINS` (your Netlify URL, comma-separated)
  - `PORT` (Railway sets this automatically)

#### Task 4.3: Deploy
- [ ] Railway auto-detects Python
- [ ] May need to set root directory: `backend`
- [ ] Set start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- [ ] Deploy

#### Task 4.4: Verify Deployment
```bash
# Test health endpoint
curl https://your-backend.railway.app/health

# Test API
curl https://your-backend.railway.app/api/decisions
```

**Deliverable:** Backend deployed and accessible

#### Task 4.5: Test Production Integration
- [ ] Test Gemini API calls from production
- [ ] Verify Datadog traces from production
- [ ] Check database connections
- [ ] Test all endpoints

**Deliverable:** Production backend fully functional

---

### Phase 5: Integration & Testing (Day 2, 2-3 hours)

#### Task 5.1: Coordinate with Frontend Lead
- [ ] Share backend URL
- [ ] Test CORS settings
- [ ] Verify API responses match frontend expectations
- [ ] Fix any integration issues

#### Task 5.2: Coordinate with Observability Lead
- [ ] Verify Datadog traces are flowing
- [ ] Test custom metrics
- [ ] Ensure tags are correct
- [ ] Help troubleshoot any Datadog issues

#### Task 5.3: Coordinate with Data/Demo Lead
- [ ] Run seed_data.py script
- [ ] Verify demo data is created
- [ ] Test replay functionality
- [ ] Ensure drift data is meaningful

**Deliverable:** Backend integrated with all other components

---

### Final Checklist
- [ ] Backend runs locally
- [ ] GCP Vertex AI integrated
- [ ] Database connected
- [ ] All API endpoints working
- [ ] Deployed to Railway (or alternative)
- [ ] Datadog APM integrated
- [ ] Custom metrics flowing
- [ ] CORS configured correctly
- [ ] Environment variables set
- [ ] Production backend accessible
- [ ] Integration tested with frontend

---

### Key Files You'll Work With
- `backend/app/main.py` - FastAPI app
- `backend/app/api/routes.py` - API endpoints
- `backend/app/services/gemini_service.py` - Vertex AI integration
- `backend/app/services/decision_service.py` - Decision logic
- `backend/app/config.py` - Configuration
- `.env` - Environment variables

### Common Issues & Solutions

**Issue:** Gemini API not working
- **Solution:** Check GCP credentials, verify Vertex AI API is enabled

**Issue:** Database connection failed
- **Solution:** Verify DATABASE_URL format, check database is accessible

**Issue:** Datadog traces not appearing
- **Solution:** Check DD_API_KEY, verify agent is running (local) or direct connection (production)

**Issue:** CORS errors
- **Solution:** Update ALLOWED_ORIGINS in environment variables

---

## 🎨 Person 2: Frontend/UI Lead

### Your Mission
Create a polished, professional UI that makes the demo compelling. Connect to the backend and ensure all user flows work smoothly.

### Prerequisites Checklist
- [ ] Node.js 18+ installed
- [ ] GitHub account
- [ ] Netlify account
- [ ] Backend URL from Backend Lead

---

### Phase 1: Local Setup & Testing (Day 1, 1-2 hours)

#### Task 1.1: Environment Setup
```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Create .env.local (if needed)
echo "VITE_API_URL=http://localhost:8000" > .env.local
```

**Deliverable:** Frontend runs locally

#### Task 1.2: Test Local Development
```bash
npm run dev
# Should open http://localhost:3000
```

**Test all components:**
- [ ] DecisionList loads
- [ ] DecisionDetail shows correctly
- [ ] ReplayComparison works
- [ ] DriftChart displays

**Deliverable:** All components render locally

---

### Phase 2: UI/UX Polish (Day 1-2, 3-4 hours)

#### Task 2.1: Improve Styling
**Files to update:**
- `frontend/src/App.css` - Main styles
- `frontend/src/components/*.css` - Component styles

**Improvements needed:**
- [ ] Professional color scheme
- [ ] Consistent spacing and typography
- [ ] Responsive design (mobile-friendly)
- [ ] Loading states
- [ ] Error states
- [ ] Hover effects
- [ ] Smooth transitions

**Design suggestions:**
- Use a modern color palette (e.g., blue/green for approve, red for deny)
- Add icons for better visual hierarchy
- Ensure good contrast for accessibility
- Make tables readable
- Add subtle shadows/borders

**Deliverable:** UI looks professional and polished

#### Task 2.2: Improve Component UX
**DecisionList:**
- [ ] Add search functionality
- [ ] Improve filter UI
- [ ] Add pagination if needed
- [ ] Show loading spinner
- [ ] Handle empty states

**DecisionDetail:**
- [ ] Better visualization of decisive factors
- [ ] Highlight key information
- [ ] Improve replay button placement
- [ ] Show confidence visually (progress bar?)

**ReplayComparison:**
- [ ] Make differences more obvious
- [ ] Add visual indicators for changes
- [ ] Improve side-by-side layout
- [ ] Highlight outcome changes

**DriftChart:**
- [ ] Improve chart readability
- [ ] Add tooltips
- [ ] Better date formatting
- [ ] Add legend if needed

**Deliverable:** All components have improved UX

#### Task 2.3: Error Handling
- [ ] Add error boundaries
- [ ] Show user-friendly error messages
- [ ] Handle API errors gracefully
- [ ] Add retry logic for failed requests
- [ ] Show loading states during API calls

**Deliverable:** Robust error handling

---

### Phase 3: Backend Integration (Day 1-2, 2-3 hours)

#### Task 3.1: Connect to Backend
**Update API configuration:**
- [ ] Verify `frontend/src/api.js` uses correct API URL
- [ ] Test with local backend first
- [ ] Then test with production backend URL

**Test all API calls:**
- [ ] Create decision
- [ ] List decisions
- [ ] Get decision detail
- [ ] Replay decision
- [ ] Get drift data

**Deliverable:** Frontend successfully connects to backend

#### Task 3.2: Fix CORS Issues
**If you see CORS errors:**
- [ ] Coordinate with Backend Lead
- [ ] Verify ALLOWED_ORIGINS includes your frontend URL
- [ ] Check browser console for specific errors
- [ ] Test with different browsers

**Deliverable:** No CORS errors

#### Task 3.3: Test All User Flows
**Flow 1: Browse Decisions**
1. Load decision list
2. Filter by outcome
3. Filter by policy version
4. Click on a decision
5. View details

**Flow 2: Replay Decision**
1. View decision detail
2. Enter prompt version (e.g., v3.1)
3. Click replay
4. View comparison
5. Verify differences are clear

**Flow 3: Drift Analysis**
1. Navigate to drift tab
2. Select time range
3. View charts
4. Verify data makes sense

**Deliverable:** All flows work end-to-end

---

### Phase 4: Frontend Deployment (Day 2, 1-2 hours)

#### Task 4.1: Build for Production
```bash
# Test production build locally
npm run build

# Check build output
ls -la dist/
```

**Deliverable:** Production build succeeds

#### Task 4.2: Netlify Setup
1. Go to [netlify.com](https://netlify.com)
2. Sign up with GitHub
3. Add new site → Import from Git
4. Connect GitHub repository

#### Task 4.3: Configure Netlify
**Build settings:**
- Base directory: `frontend`
- Build command: `npm run build`
- Publish directory: `frontend/dist`

**Environment variables:**
- `VITE_API_URL` = your Railway backend URL (e.g., `https://your-app.railway.app`)

**Deliverable:** Netlify configured

#### Task 4.4: Deploy
- [ ] Push code to GitHub
- [ ] Netlify auto-deploys
- [ ] Check deployment logs
- [ ] Verify site is accessible

**Deliverable:** Frontend deployed to Netlify

#### Task 4.5: Test Production
- [ ] Visit Netlify URL
- [ ] Test all features
- [ ] Verify API calls work
- [ ] Check on mobile device
- [ ] Test in different browsers

**Deliverable:** Production frontend fully functional

---

### Phase 5: Final Polish (Day 2-3, 1-2 hours)

#### Task 5.1: Coordinate with Data/Demo Lead
- [ ] Test with demo data
- [ ] Verify UI shows data correctly
- [ ] Ensure demo flow is smooth
- [ ] Fix any UI issues that affect demo

#### Task 5.2: Performance Optimization
- [ ] Check bundle size
- [ ] Optimize images/assets
- [ ] Add loading states
- [ ] Optimize API calls

#### Task 5.3: Accessibility
- [ ] Check keyboard navigation
- [ ] Verify color contrast
- [ ] Add ARIA labels if needed
- [ ] Test with screen reader (optional)

**Deliverable:** Polished, production-ready frontend

---

### Final Checklist
- [ ] Frontend runs locally
- [ ] UI is polished and professional
- [ ] All components work correctly
- [ ] Error handling implemented
- [ ] Connected to backend API
- [ ] No CORS errors
- [ ] All user flows tested
- [ ] Deployed to Netlify
- [ ] Production site works
- [ ] Mobile responsive
- [ ] Works with demo data

---

### Key Files You'll Work With
- `frontend/src/App.jsx` - Main app component
- `frontend/src/components/DecisionList.jsx` - Decision list
- `frontend/src/components/DecisionDetail.jsx` - Decision detail
- `frontend/src/components/ReplayComparison.jsx` - Replay view
- `frontend/src/components/DriftChart.jsx` - Drift chart
- `frontend/src/api.js` - API client
- `frontend/src/App.css` - Main styles
- `frontend/vite.config.js` - Build configuration

### Common Issues & Solutions

**Issue:** API calls failing
- **Solution:** Check VITE_API_URL, verify backend is running, check CORS

**Issue:** Build fails
- **Solution:** Check Node version, clear node_modules, reinstall dependencies

**Issue:** Styling looks broken
- **Solution:** Check CSS imports, verify build includes styles

**Issue:** Charts not showing
- **Solution:** Verify Recharts is installed, check data format

---

## 📊 Person 3: Observability/Datadog Lead

### Your Mission
Set up comprehensive Datadog observability - dashboard, monitors, and incidents. Make sure judges can see the value of your observability strategy.

### Prerequisites Checklist
- [ ] Datadog account (14-day free trial)
- [ ] Backend deployed (from Backend Lead)
- [ ] Datadog API key
- [ ] Access to Datadog UI

---

### Phase 1: Datadog Account Setup (Day 1, 30 minutes)

#### Task 1.1: Create Account
1. Go to [datadoghq.com](https://datadoghq.com)
2. Sign up for 14-day free trial
3. Complete onboarding

#### Task 1.2: Get Credentials
- [ ] Note your Datadog organization name
- [ ] Get API key: Organization Settings → API Keys
- [ ] Get Application key: Organization Settings → Application Keys (for dashboard import)
- [ ] Note your Datadog site (datadoghq.com or datadoghq.eu)

**Deliverable:** Datadog account ready

---

### Phase 2: Dashboard Setup (Day 1-2, 2-3 hours)

#### Task 2.1: Import Dashboard
**Option A: Via UI**
1. Go to Dashboards → New Dashboard
2. Click "Import Dashboard JSON"
3. Copy contents from `datadog/dashboards/decision-forensics.json`
4. Paste and import
5. Save dashboard

**Option B: Via API**
```bash
curl -X POST "https://api.datadoghq.com/api/v1/dashboard" \
  -H "Content-Type: application/json" \
  -H "DD-API-KEY: ${DD_API_KEY}" \
  -H "DD-APPLICATION-KEY: ${DD_APP_KEY}" \
  -d @datadog/dashboards/decision-forensics.json
```

**Deliverable:** Dashboard imported

#### Task 2.2: Customize Dashboard
**Add/modify widgets:**
- [ ] Decision request rate
- [ ] Decision latency
- [ ] Error rate
- [ ] Decision count by outcome
- [ ] Average confidence
- [ ] Replay count
- [ ] Decisions by policy version
- [ ] Confidence distribution

**Verify data:**
- [ ] Widgets show data (may need to wait for traffic)
- [ ] Time ranges work correctly
- [ ] Metrics are accurate

**Deliverable:** Dashboard customized and showing data

#### Task 2.3: Test Dashboard
- [ ] Generate some traffic (use traffic_generator.py)
- [ ] Verify widgets update
- [ ] Check different time ranges
- [ ] Verify all metrics appear

**Deliverable:** Dashboard fully functional

---

### Phase 3: Monitor Setup (Day 1-2, 2-3 hours)

#### Task 3.1: Import Monitors
**For each monitor in `datadog/monitors/detection-rules.json`:**

1. Go to Monitors → New Monitor
2. Select monitor type (Metric Alert, Trace Analytics, etc.)
3. Configure query from JSON
4. Set thresholds
5. Configure notifications
6. Add tags
7. Save monitor

**Required monitors:**
- [ ] **Monitor 1:** Decision Endpoint Error Rate > 5%
- [ ] **Monitor 2:** Denial Rate Spike Detected
- [ ] **Monitor 3:** Low Confidence Decisions Threshold
- [ ] **Monitor 4:** Decision Latency SLO Breach

**Deliverable:** All 4 monitors created

#### Task 3.2: Configure Monitor Notifications
**For each monitor:**
- [ ] Set notification message (include decision context)
- [ ] Configure alert recipients (your email)
- [ ] Add @webhook-datadog-incident (if using incident management)
- [ ] Test notifications

**Deliverable:** Monitors configured with notifications

#### Task 3.3: Test Monitor Triggers
**Test each monitor:**
1. **Error Rate Monitor:**
   - Temporarily break an endpoint
   - Verify monitor triggers
   - Check notification

2. **Denial Rate Spike:**
   - Generate many DENY decisions
   - Verify monitor detects spike
   - Check alert

3. **Low Confidence:**
   - Create decisions with low confidence
   - Verify monitor triggers
   - Check notification

4. **Latency SLO:**
   - Simulate slow responses
   - Verify monitor triggers
   - Check alert

**Deliverable:** All monitors tested and working

---

### Phase 4: Incident Management (Day 2, 1-2 hours)

#### Task 4.1: Set Up Incident Management
1. Go to Incident Management in Datadog
2. Configure incident settings
3. Set up incident templates (optional)

#### Task 4.2: Create Test Incident
**When a monitor triggers:**
1. Go to the triggered monitor
2. Create incident from monitor
3. Add decision context:
   - Recent decision IDs
   - Policy versions in use
   - Links to decision detail pages
4. Add investigation steps
5. Save incident

**Deliverable:** Incident creation process tested

#### Task 4.3: Capture Incident Screenshots
**For submission, capture:**
- [ ] Screenshot of monitor in triggered state
- [ ] Screenshot of incident created
- [ ] Screenshot showing decision context in incident
- [ ] Screenshot of dashboard showing the issue

**Deliverable:** Screenshots ready for submission

---

### Phase 5: Verify Observability (Day 2, 1-2 hours)

#### Task 5.1: Verify APM Traces
- [ ] Go to APM → Services
- [ ] Find "decision-forensics" service
- [ ] Verify traces appear
- [ ] Check trace details include:
  - decision_id tag
  - outcome tag
  - policy_version tag
  - confidence tag

**Deliverable:** APM traces working correctly

#### Task 5.2: Verify Custom Metrics
- [ ] Go to Metrics Explorer
- [ ] Search for `decision.count`
- [ ] Search for `decision.confidence`
- [ ] Search for `decision.replay.count`
- [ ] Verify metrics have correct tags

**Deliverable:** Custom metrics visible

#### Task 5.3: Verify Logs (Optional)
- [ ] Check if logs are flowing
- [ ] Verify log structure
- [ ] Test log search functionality

**Deliverable:** Logs working (if implemented)

---

### Phase 6: Documentation (Day 2-3, 1-2 hours)

#### Task 6.1: Document Observability Strategy
**Create document explaining:**
- [ ] Why you chose these metrics
- [ ] Rationale for detection rules
- [ ] How incidents provide context
- [ ] Innovation highlights

**File:** `OBSERVABILITY_STRATEGY.md`

**Deliverable:** Strategy documented

#### Task 6.2: Document Detection Rules
**For each monitor, document:**
- [ ] What it monitors
- [ ] Why it's important
- [ ] Threshold rationale
- [ ] What actions it triggers

**Deliverable:** Detection rules documented

#### Task 6.3: Prepare Submission Materials
- [ ] Dashboard link (make it public or screenshot)
- [ ] Monitor configurations (screenshots)
- [ ] Incident examples (screenshots)
- [ ] Metrics explanation

**Deliverable:** All submission materials ready

---

### Final Checklist
- [ ] Datadog account created
- [ ] Dashboard imported and customized
- [ ] All 4 monitors created
- [ ] Monitors tested and triggering correctly
- [ ] Incident management configured
- [ ] APM traces visible
- [ ] Custom metrics flowing
- [ ] Screenshots captured
- [ ] Documentation written
- [ ] Submission materials ready

---

### Key Files You'll Work With
- `datadog/dashboards/decision-forensics.json` - Dashboard config
- `datadog/monitors/detection-rules.json` - Monitor configs
- `datadog/setup.md` - Setup instructions

### Common Issues & Solutions

**Issue:** Dashboard shows no data
- **Solution:** Generate traffic, wait a few minutes, check time range

**Issue:** Monitors not triggering
- **Solution:** Check query syntax, verify metrics exist, test with manual trigger

**Issue:** Metrics not appearing
- **Solution:** Verify backend is sending metrics, check DD_API_KEY, wait for data to appear

**Issue:** Incidents not creating
- **Solution:** Check incident management permissions, verify webhook configuration

---

## 📝 Person 4: Data/Demo Narrative Lead

### Your Mission
Make the demo compelling and meaningful. Curate data that tells a story, ensure the demo flows smoothly, and create the submission video and documentation.

### Prerequisites Checklist
- [ ] Python 3.11+ (to modify seed script)
- [ ] Backend deployed (from Backend Lead)
- [ ] Frontend deployed (from Frontend Lead)
- [ ] Video recording software (OBS, QuickTime, etc.)
- [ ] Video editing software (optional but recommended)

---

### Phase 1: Understand the Story (Day 1, 1 hour)

#### Task 1.1: Review Demo Requirements
**Read:**
- [ ] `README.md` - Demo flow section
- [ ] `datadog_challenge.md` - Submission requirements
- [ ] Current `seed_data.py` - Understand data structure

**Understand:**
- [ ] What story you need to tell
- [ ] What makes a good denied loan example
- [ ] What replay should demonstrate
- [ ] What drift should show

**Deliverable:** Clear understanding of demo narrative

#### Task 1.2: Define Demo Scenarios
**Create scenarios:**
1. **Perfect Denied Loan:**
   - Credit score: 620 (just below threshold)
   - Debt-to-income: 0.6 (high)
   - Clear denial reasons
   - Policy: v3.2

2. **Replay That Changes Outcome:**
   - Same loan as above
   - Replay with v3.1 (more lenient)
   - Should change to APPROVE

3. **Drift Pattern:**
   - Week 1-2: Most denials due to credit_score
   - Week 3-4: Shift to debt_to_income as main factor
   - Shows meaningful policy evolution

**Deliverable:** Demo scenarios defined

---

### Phase 2: Curate Demo Data (Day 1-2, 3-4 hours)

#### Task 2.1: Modify Seed Data Script
**Update `scripts/seed_data.py` to create specific scenarios:**

```python
# Add function to create "demo loan"
def create_demo_loan(db):
    """Create the perfect denied loan for demo."""
    # Specific loan that tells a story
    # Credit: 620, DTI: 0.6, etc.
    pass

# Modify historical data to show drift
# Week 1-2: credit_score denials
# Week 3-4: debt_to_income denials
```

**Requirements:**
- [ ] Create specific "demo loan" (denied, clear reasons)
- [ ] Ensure replay changes outcome
- [ ] Create historical data showing drift
- [ ] Make data tell a story

**Deliverable:** Seed script creates meaningful data

#### Task 2.2: Generate Demo Data
```bash
# Run seed script
python scripts/seed_data.py

# Verify data
# Check database or use API to verify:
# - Demo loan exists
# - Historical data shows patterns
# - Replay will work
```

**Deliverable:** Demo data in database

#### Task 2.3: Test Demo Scenarios
**Test each scenario:**
1. **Denied Loan:**
   - [ ] Find the demo loan in UI
   - [ ] Verify it shows clear denial reasons
   - [ ] Check decisive factors make sense

2. **Replay:**
   - [ ] Replay demo loan with v3.1
   - [ ] Verify outcome changes
   - [ ] Check comparison shows differences

3. **Drift:**
   - [ ] View drift chart
   - [ ] Verify patterns are visible
   - [ ] Check time series makes sense

**Deliverable:** All scenarios tested and working

#### Task 2.4: Create Data That Triggers Monitors
**For Datadog monitors, create data that:**
- [ ] Triggers error rate monitor (temporarily)
- [ ] Triggers denial spike monitor
- [ ] Triggers low confidence monitor
- [ ] Triggers latency monitor

**Deliverable:** Data ready to demonstrate monitors

---

### Phase 3: Demo Flow Testing (Day 2, 2-3 hours)

#### Task 3.1: Script the 90-Second Demo
**Write script:**
```
0:00-0:15 - "Here's a denied loan application"
0:15-0:30 - "Let's see why it was denied - credit score 620, DTI 0.6"
0:30-0:45 - "What if we used last week's policy? Let's replay..."
0:45-1:00 - "Interesting - it would have been approved!"
1:00-1:15 - "Now let's see how our denial reasons changed over time"
1:15-1:30 - "Notice the shift from credit_score to debt_to_income"
1:30-1:45 - "And here's our Datadog dashboard showing observability"
1:45-2:00 - "When a monitor triggers, we get incidents with decision context"
```

**Deliverable:** Demo script written

#### Task 3.2: Practice Demo Flow
**Practice the 90-second flow:**
1. [ ] Show denied loan (15 seconds)
2. [ ] Show why denied (15 seconds)
3. [ ] Replay with old policy (15 seconds)
4. [ ] Show outcome changed (15 seconds)
5. [ ] Show drift chart (15 seconds)
6. [ ] Show Datadog dashboard (15 seconds)

**Time it:**
- [ ] First run: ___ seconds
- [ ] Second run: ___ seconds
- [ ] Third run: ___ seconds
- [ ] Target: ≤90 seconds

**Deliverable:** Demo flow practiced and timed

#### Task 3.3: Identify Demo Issues
**Check for:**
- [ ] Slow loading times
- [ ] Confusing UI elements
- [ ] Missing data
- [ ] Broken features
- [ ] Unclear explanations

**Fix or document:**
- [ ] Report issues to relevant team members
- [ ] Document workarounds if needed

**Deliverable:** Demo flow smooth and polished

---

### Phase 4: Video Walkthrough (Day 2-3, 3-4 hours)

#### Task 4.1: Plan Video Content
**3-minute video should cover:**
1. **Overview (30 seconds):**
   - What is AI Decision Forensics?
   - Why is it different?

2. **Observability Strategy (60 seconds):**
   - How you monitor decisions
   - Key metrics and signals
   - Why these matter

3. **Detection Rules (60 seconds):**
   - What rules you created
   - Why you chose them
   - How they help

4. **Innovation Highlights (30 seconds):**
   - What makes this unique
   - Key differentiators

**Deliverable:** Video plan created

#### Task 4.2: Record Video
**Setup:**
- [ ] Screen recording software ready
- [ ] Microphone for narration (optional)
- [ ] Clean browser/bookmarks
- [ ] Demo data loaded
- [ ] All services running

**Record:**
- [ ] Introduction and overview
- [ ] Live demo of application
- [ ] Datadog dashboard walkthrough
- [ ] Monitor and incident examples
- [ ] Closing remarks

**Tips:**
- Record in high resolution (1080p minimum)
- Speak clearly
- Show, don't just tell
- Highlight key features
- Keep it under 3 minutes

**Deliverable:** Video recorded

#### Task 4.3: Edit Video (Optional but Recommended)
**Editing tasks:**
- [ ] Trim unnecessary parts
- [ ] Add annotations/highlights
- [ ] Add title card
- [ ] Add transitions
- [ ] Ensure audio is clear
- [ ] Add captions (optional)

**Deliverable:** Polished video ready

---

### Phase 5: Documentation (Day 2-3, 2-3 hours)

#### Task 5.1: Update README
**Ensure README includes:**
- [ ] Clear project description
- [ ] Architecture overview
- [ ] Setup instructions
- [ ] Deployment guide
- [ ] Demo instructions
- [ ] API documentation
- [ ] License (OSI approved)

**Deliverable:** README complete

#### Task 5.2: Create Observability Documentation
**Document:**
- [ ] Observability strategy
- [ ] Rationale for metrics
- [ ] Detection rules explanation
- [ ] Incident management approach

**File:** `OBSERVABILITY_STRATEGY.md` (or add to README)

**Deliverable:** Observability documented

#### Task 5.3: Create Submission Materials
**Prepare:**
- [ ] Video walkthrough (upload to YouTube/Vimeo)
- [ ] Dashboard screenshots
- [ ] Monitor screenshots
- [ ] Incident example screenshots
- [ ] GitHub repo link
- [ ] Hosted application URL
- [ ] Datadog org name

**Deliverable:** All submission materials ready

---

### Phase 6: Final Demo Prep (Day 3, 1-2 hours)

#### Task 6.1: Final Demo Run-Through
**Test complete flow:**
- [ ] All services running
- [ ] Demo data loaded
- [ ] UI working
- [ ] Backend responding
- [ ] Datadog showing data
- [ ] Demo flows smoothly

**Deliverable:** Demo ready for presentation

#### Task 6.2: Create Demo Checklist
**Checklist for demo day:**
- [ ] Backend URL accessible
- [ ] Frontend URL accessible
- [ ] Datadog dashboard accessible
- [ ] Demo data loaded
- [ ] All features tested
- [ ] Backup plan if something breaks

**Deliverable:** Demo checklist created

#### Task 6.3: Coordinate Final Testing
**Work with team:**
- [ ] Test with Backend Lead
- [ ] Test with Frontend Lead
- [ ] Test with Observability Lead
- [ ] Fix any last-minute issues

**Deliverable:** Team aligned and ready

---

### Final Checklist
- [ ] Demo scenarios defined
- [ ] Seed script modified
- [ ] Demo data generated
- [ ] All scenarios tested
- [ ] 90-second demo scripted
- [ ] Demo flow practiced
- [ ] Video walkthrough recorded
- [ ] Video edited (if needed)
- [ ] README updated
- [ ] Observability documented
- [ ] Submission materials ready
- [ ] Final demo tested
- [ ] Team coordinated

---

### Key Files You'll Work With
- `scripts/seed_data.py` - Data generation
- `scripts/traffic_generator.py` - Traffic generation
- `README.md` - Main documentation
- `OBSERVABILITY_STRATEGY.md` - Observability docs (create this)

### Common Issues & Solutions

**Issue:** Replay doesn't change outcome
- **Solution:** Modify seed data to ensure policy differences are significant enough

**Issue:** Drift chart doesn't show patterns
- **Solution:** Create more historical data with clear patterns, adjust time ranges

**Issue:** Demo takes too long
- **Solution:** Practice more, remove unnecessary steps, focus on key features

**Issue:** Video too long
- **Solution:** Edit more aggressively, focus on required elements only

---

## 🎯 Team Coordination

### Daily Standups (15 minutes)
**Each person shares:**
- What I completed yesterday
- What I'm working on today
- Any blockers

### Key Integration Points
1. **Backend → Frontend:** API URL, CORS, endpoints
2. **Backend → Observability:** Metrics, traces, tags
3. **Backend → Data/Demo:** Seed script, demo data
4. **Frontend → Data/Demo:** UI testing, demo flow
5. **Observability → Data/Demo:** Dashboard, monitors, incidents
6. **Data/Demo → All:** Demo requirements, testing

### Communication Channels
- **GitHub Issues:** Track tasks and bugs
- **Slack/Discord:** Real-time communication
- **Shared Google Doc:** Demo script, notes
- **GitHub PRs:** Code reviews

### Critical Path
1. **Day 1:** Backend deployed → Frontend can connect
2. **Day 1-2:** Datadog setup → Observability working
3. **Day 2:** Demo data created → Demo can be tested
4. **Day 2-3:** Video created → Submission ready

---

## 📋 Submission Checklist (Final)

### Required Items
- [ ] Hosted application URL (Netlify + Railway)
- [ ] Public GitHub repo with:
  - [ ] OSI approved license
  - [ ] Instrumented LLM application
  - [ ] README with deployment instructions
  - [ ] JSON export of Datadog config
  - [ ] Datadog org name
- [ ] Traffic generator script
- [ ] 3-minute video walkthrough
- [ ] Evidence of strategy:
  - [ ] Dashboard link/screenshots
  - [ ] Detection rules rationale
  - [ ] Incident example with screenshots

### Quality Checks
- [ ] Application works end-to-end
- [ ] Demo is compelling and clear
- [ ] Documentation is complete
- [ ] Video is professional
- [ ] All requirements met

---

## 🚀 Success Criteria

**Technical:**
- ✅ Backend deployed and working
- ✅ Frontend deployed and working
- ✅ Datadog fully configured
- ✅ All features functional

**Demo:**
- ✅ 90-second demo flows smoothly
- ✅ Story is clear and compelling
- ✅ Judges understand the value
- ✅ Video is professional

**Submission:**
- ✅ All required materials provided
- ✅ Documentation is complete
- ✅ Code is clean and organized
- ✅ Repo is public and accessible

---

**Good luck! You've got this! 🎉**

