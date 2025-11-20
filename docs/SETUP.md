# BeatSuite Setup Guide

Complete step-by-step instructions for setting up the BeatSuite Pediatric Ambient Control System.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Backend Setup](#backend-setup)
- [Frontend Setup](#frontend-setup)
- [Google Cloud Setup](#google-cloud-setup)
- [Verification](#verification)
- [Development Workflow](#development-workflow)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

| Software | Version | Purpose | Installation |
|----------|---------|---------|--------------|
| **Python** | 3.11+ | Backend runtime | https://python.org/downloads |
| **Node.js** | 16.0+ | Frontend runtime | https://nodejs.org |
| **npm** | 8.0+ | Frontend package manager | Included with Node.js |
| **Git** | 2.0+ | Version control | https://git-scm.com |
| **Google Cloud SDK** | Latest | GCP deployment | https://cloud.google.com/sdk |

### Optional Software

| Software | Purpose |
|----------|---------|
| **VS Code** | Recommended IDE |
| **Postman** | API testing |
| **Docker** | Containerization (production) |

### System Requirements

- **OS**: macOS, Linux, or Windows with WSL2
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 2GB free space
- **Network**: Internet connection for API calls

---

## Quick Start

**For the impatient** - Get running in 5 minutes:

```bash
# 1. Clone repository
git clone https://github.com/your-org/beatsuite.git
cd beatsuite

# 2. Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your GCP credentials
uvicorn main:app --reload

# 3. Frontend setup (new terminal)
cd ../frontend
npm install
cp .env.example .env
# Edit .env with backend URL
npm start

# 4. Open browser
# http://localhost:3000
```

**Continue reading for detailed instructions...**

---

## Backend Setup

### Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/your-org/beatsuite.git
cd beatsuite/backend
```

### Step 2: Create Virtual Environment

**macOS/Linux**:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**:
```cmd
python -m venv venv
venv\Scripts\activate
```

**Verification**:
```bash
which python  # Should show path in venv/
python --version  # Should be 3.11+
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected installation time**: 2-3 minutes

**Key packages installed**:
- `fastapi==0.104.1` - Web framework
- `uvicorn[standard]==0.24.0` - ASGI server
- `google-cloud-aiplatform==1.38.1` - Vertex AI SDK
- `pydantic==2.5.2` - Data validation
- `python-dotenv==1.0.0` - Environment variables

**Verify installation**:
```bash
pip list | grep fastapi
pip list | grep google-cloud
```

### Step 4: Configure Environment Variables

```bash
# Copy template
cp .env.example .env

# Edit with your preferred editor
nano .env  # or vim, code, etc.
```

**Required variables** (`.env`):

```env
# ============================================================================
# Google Cloud Platform Configuration
# ============================================================================

# GCP Project ID (REQUIRED)
GCP_PROJECT_ID=your-project-id

# GCP Region (REQUIRED)
GCP_REGION=us-central1

# Path to service account key (REQUIRED for local development)
GOOGLE_APPLICATION_CREDENTIALS=./service-account-key.json

# ============================================================================
# Vertex AI Configuration
# ============================================================================

# Gemini Model (use flash for faster responses, pro for better quality)
GEMINI_MODEL=gemini-2.0-flash-exp

# Agent timeout in seconds
AGENT_TIMEOUT=30

# ============================================================================
# API Configuration
# ============================================================================

# API environment
ENVIRONMENT=development

# Enable debug logging
DEBUG=true

# CORS origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# ============================================================================
# Optional: Music Service APIs (if using external services)
# ============================================================================

# Spotify API (optional)
# SPOTIFY_CLIENT_ID=your-client-id
# SPOTIFY_CLIENT_SECRET=your-client-secret

# YouTube Data API (optional)
# YOUTUBE_API_KEY=your-api-key
```

**How to get values**:

1. **GCP_PROJECT_ID**: From Google Cloud Console → Project selector
2. **GCP_REGION**: Choose closest region (us-central1, europe-west1, asia-east1)
3. **GOOGLE_APPLICATION_CREDENTIALS**: Download from IAM & Admin → Service Accounts
4. **GEMINI_MODEL**: Use `gemini-2.0-flash-exp` for development

### Step 5: Set Up Google Cloud Credentials

**Option A: Service Account Key (Local Development)**

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Navigate to **IAM & Admin → Service Accounts**
3. Click **Create Service Account**
4. Name: `beatsuite-dev`
5. Grant roles:
   - `Vertex AI User`
   - `AI Platform Developer`
6. Click **Create Key** → JSON
7. Save as `service-account-key.json` in `backend/` directory
8. **IMPORTANT**: Add to `.gitignore` (already done)

**Option B: Application Default Credentials (Recommended for development)**

```bash
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

Then remove or comment out `GOOGLE_APPLICATION_CREDENTIALS` in `.env`.

### Step 6: Initialize Configuration

```bash
# Test configuration loading
python -c "from config import Config; print(Config().GCP_PROJECT_ID)"
```

**Expected output**: Your GCP project ID

**If error**: Check `.env` file syntax and ensure all required variables are set.

### Step 7: Run Backend Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Startup logs should show**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 8: Verify Backend

**Open new terminal** and test:

```bash
# Health check
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","timestamp":"2025-11-19T23:00:00.000Z","version":"1.0.0"}

# System status
curl http://localhost:8000/status

# API documentation (open in browser)
open http://localhost:8000/docs
```

**If successful**: Backend is ready! ✅

---

## Frontend Setup

### Step 1: Navigate to Frontend Directory

```bash
cd ../frontend  # From backend directory
# OR
cd frontend  # From project root
```

### Step 2: Install Dependencies

```bash
npm install
```

**Expected installation time**: 1-2 minutes

**Key packages installed**:
- `react@18.2.0` - UI library
- `react-scripts@5.0.1` - Build tooling
- `tailwindcss@3.4.0` - CSS framework
- `prop-types@15.8.1` - Type checking

**Verify installation**:
```bash
npm list react
npm list tailwindcss
```

### Step 3: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit configuration
nano .env
```

**Required variables** (`.env`):

```env
# Backend API URL
REACT_APP_API_URL=http://localhost:8000

# API timeout (milliseconds)
REACT_APP_API_TIMEOUT=30000

# Development mode features
REACT_APP_DEV_MODE=true

# Enable features
REACT_APP_ENABLE_EXPORT=true
REACT_APP_ENABLE_PRESETS=true

# UI configuration
REACT_APP_LAMP_TRANSITION_DURATION=2
REACT_APP_HEALTH_CHECK_INTERVAL=30000
REACT_APP_MAX_LOG_ENTRIES=100
```

**Important**: All environment variables MUST be prefixed with `REACT_APP_`

### Step 4: Start Development Server

```bash
npm start
```

**Startup process**:
1. Webpack compilation (30-60 seconds on first run)
2. Browser automatically opens to `http://localhost:3000`
3. Hot reload enabled (changes reflect immediately)

**Expected logs**:
```
Compiled successfully!

You can now view beatsuite-frontend in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.1.100:3000

Note that the development build is not optimized.
To create a production build, use npm run build.

webpack compiled successfully
```

### Step 5: Verify Frontend

**In browser** (`http://localhost:3000`):

1. ✅ App loads without errors
2. ✅ Header shows "BeatSuite" title
3. ✅ API status indicator shows **green dot** ("Backend Connected")
4. ✅ All components render (StateController, PresetButtons, etc.)
5. ✅ No console errors (press F12 → Console tab)

**If API status shows red**:
- Ensure backend is running on port 8000
- Check `REACT_APP_API_URL` in `.env`
- Check browser console for CORS errors

---

## Google Cloud Setup

### Step 1: Create GCP Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click **Select a project → New Project**
3. Project name: `beatsuite-hackathon`
4. Click **Create**
5. **Copy Project ID** (e.g., `beatsuite-hackathon-123456`)

### Step 2: Enable Billing

1. Navigate to **Billing**
2. Link to billing account
3. **Note**: Vertex AI requires billing enabled

**Free tier**: $300 credit for new accounts

### Step 3: Enable Required APIs

```bash
# Authenticate
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable compute.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

**Verify APIs enabled**:
```bash
gcloud services list --enabled | grep -E 'aiplatform|compute|run'
```

### Step 4: Create Service Account

```bash
# Create service account
gcloud iam service-accounts create beatsuite-dev \
    --display-name="BeatSuite Development"

# Get service account email
SERVICE_ACCOUNT=beatsuite-dev@YOUR_PROJECT_ID.iam.gserviceaccount.com

# Grant roles
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT" \
    --role="roles/ml.developer"

# Create and download key
gcloud iam service-accounts keys create service-account-key.json \
    --iam-account=$SERVICE_ACCOUNT

# Move key to backend directory
mv service-account-key.json backend/
```

### Step 5: Test Vertex AI Connection

```bash
cd backend
source venv/bin/activate

# Test Vertex AI
python -c "
from google.cloud import aiplatform
aiplatform.init(project='YOUR_PROJECT_ID', location='us-central1')
print('✅ Vertex AI connection successful!')
"
```

### Step 6: Configure Region

**Choose closest region**:
- US: `us-central1`, `us-east1`
- Europe: `europe-west1`, `europe-west4`
- Asia: `asia-east1`, `asia-northeast1`

Update in `.env`:
```env
GCP_REGION=us-central1
```

---

## Verification

### Backend Verification Checklist

```bash
# 1. Health check
curl http://localhost:8000/health
# ✅ Should return: {"status":"healthy",...}

# 2. System status
curl http://localhost:8000/status
# ✅ Should return: {"api_status":"operational",...}

# 3. Presets endpoint
curl http://localhost:8000/presets
# ✅ Should return: Array of 5 preset scenarios

# 4. Validation endpoint
curl -X POST http://localhost:8000/validate \
  -H "Content-Type: application/json" \
  -d '{"age_group":"3-7","heart_rate":"70-90","movement":"M3","medical_context":"typical"}'
# ✅ Should return: {"is_valid":true,...}

# 5. Orchestration endpoint (tests AI agents)
curl -X POST http://localhost:8000/orchestrate \
  -H "Content-Type: application/json" \
  -d '{"age_group":"3-7","heart_rate":"70-90","movement":"M3","medical_context":"anxiety"}'
# ✅ Should return: Full orchestration response with light and music
# ⏱️ May take 5-10 seconds (AI processing)
```

### Frontend Verification Checklist

**In browser** (`http://localhost:3000`):

1. **Header**:
   - ✅ Shows "BeatSuite" title
   - ✅ API status indicator is green
   - ✅ Shows backend URL

2. **Preset Buttons**:
   - ✅ 5 preset cards visible
   - ✅ Click "Anxious Teen" → Loading spinner appears
   - ✅ Results display after 5-10 seconds

3. **State Controller**:
   - ✅ All segmented buttons render
   - ✅ Select: Age=3-7, HR=40-50, Movement=M5
   - ✅ Red error banner appears (invalid correlation)
   - ✅ Change Movement to M1 → Error clears

4. **Lamp Visualizer**:
   - ✅ Lamp displays with color
   - ✅ Color transitions smoothly (2 seconds)
   - ✅ Glow effect visible
   - ✅ Shows color code and lux value

5. **Music Player**:
   - ✅ Shows track title and artist
   - ✅ YouTube player embeds correctly
   - ✅ Volume indicator shows
   - ✅ Playlist shows multiple tracks

6. **Activity Log**:
   - ✅ New activities appear at top
   - ✅ Filter buttons work (All/Valid/Invalid)
   - ✅ Export button downloads JSON
   - ✅ Clear button works

### Integration Verification

**End-to-end test**:

1. Select preset "Sleeping Infant"
2. Wait for orchestration (~5-10s)
3. Verify results:
   - ✅ Lamp shows warm amber color (~50 lux)
   - ✅ Music shows lullaby (low volume ~15%)
   - ✅ Activity log shows new entry
   - ✅ Summary text appears

**Expected behavior**:
- Frontend makes POST request to `/orchestrate`
- Backend validates state with Safety Monitor
- AI agents process request (Maestro → Environment + Music Therapist)
- Response returns in 5-10 seconds
- UI updates with results
- Activity added to log

---

## Development Workflow

### Running Both Services

**Option 1: Two Terminals**

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend
npm start
```

**Option 2: tmux/screen (Advanced)**

```bash
# Create tmux session
tmux new -s beatsuite

# Split window
Ctrl+B then "

# Top pane: Backend
cd backend && source venv/bin/activate && uvicorn main:app --reload

# Switch to bottom pane
Ctrl+B then ↓

# Bottom pane: Frontend
cd frontend && npm start
```

### Making Changes

**Backend changes**:
- Edit Python files in `backend/`
- Server auto-reloads (uvicorn `--reload` flag)
- Refresh browser to see API changes

**Frontend changes**:
- Edit React files in `frontend/src/`
- Browser auto-refreshes (hot reload)
- Changes appear instantly

### Testing Changes

**Backend**:
```bash
# Run unit tests
pytest backend/tests/ -v

# With coverage
pytest backend/tests/ --cov=backend --cov-report=html

# Specific test file
pytest backend/tests/test_state_manager.py -v
```

**Frontend**:
```bash
# Run tests
npm test

# With coverage
npm test -- --coverage

# Update snapshots
npm test -- -u
```

### Code Quality

**Backend**:
```bash
# Format code
black backend/

# Lint
flake8 backend/

# Type check
mypy backend/
```

**Frontend**:
```bash
# Format code
npm run format

# Lint
npm run lint

# Fix auto-fixable issues
npm run lint -- --fix
```

---

## Deployment

### Backend Deployment (Cloud Run)

**Step 1: Build Docker Image**

```bash
cd backend

# Build image
docker build -t gcr.io/YOUR_PROJECT_ID/beatsuite-backend:v1 .

# Test locally
docker run -p 8000:8000 \
  -e GCP_PROJECT_ID=YOUR_PROJECT_ID \
  -e GCP_REGION=us-central1 \
  gcr.io/YOUR_PROJECT_ID/beatsuite-backend:v1
```

**Step 2: Push to Container Registry**

```bash
# Push image
docker push gcr.io/YOUR_PROJECT_ID/beatsuite-backend:v1
```

**Step 3: Deploy to Cloud Run**

```bash
gcloud run deploy beatsuite-backend \
  --image gcr.io/YOUR_PROJECT_ID/beatsuite-backend:v1 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=YOUR_PROJECT_ID,GCP_REGION=us-central1 \
  --memory 2Gi \
  --cpu 2 \
  --timeout 60s \
  --max-instances 10
```

**Step 4: Get Backend URL**

```bash
gcloud run services describe beatsuite-backend \
  --region us-central1 \
  --format 'value(status.url)'
```

**Copy this URL** (e.g., `https://beatsuite-backend-abc123.run.app`)

### Frontend Deployment (Firebase Hosting)

**Step 1: Install Firebase CLI**

```bash
npm install -g firebase-tools
```

**Step 2: Login to Firebase**

```bash
firebase login
```

**Step 3: Initialize Firebase**

```bash
cd frontend

firebase init hosting

# Select:
# - Use existing project: beatsuite-hackathon
# - Public directory: build
# - Configure as SPA: Yes
# - Overwrite index.html: No
```

**Step 4: Update Environment for Production**

```bash
# Edit .env.production
echo "REACT_APP_API_URL=https://beatsuite-backend-abc123.run.app" > .env.production
```

**Step 5: Build and Deploy**

```bash
# Create production build
npm run build

# Deploy to Firebase
firebase deploy --only hosting

# Get hosting URL
firebase hosting:sites:list
```

**Frontend will be available at**: `https://beatsuite-hackathon.web.app`

---

## Troubleshooting

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for detailed solutions.

### Common Issues

**Backend won't start**:
- ✅ Check Python version: `python --version` (should be 3.11+)
- ✅ Verify virtual environment is activated
- ✅ Check `.env` file exists and has correct values
- ✅ Ensure port 8000 is not in use: `lsof -i :8000`

**Frontend won't start**:
- ✅ Check Node version: `node --version` (should be 16+)
- ✅ Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
- ✅ Check `.env` file has `REACT_APP_API_URL`
- ✅ Ensure port 3000 is not in use

**CORS errors**:
- ✅ Backend `CORS_ORIGINS` includes `http://localhost:3000`
- ✅ Frontend `REACT_APP_API_URL` matches backend URL exactly
- ✅ Restart both services

**Vertex AI errors**:
- ✅ Check service account has correct roles
- ✅ Verify `GOOGLE_APPLICATION_CREDENTIALS` points to valid JSON file
- ✅ Ensure Vertex AI API is enabled
- ✅ Check GCP project has billing enabled

---

## Next Steps

After successful setup:

1. ✅ Read [API.md](./API.md) - Understand API endpoints
2. ✅ Read [ARCHITECTURE.md](./ARCHITECTURE.md) - Learn system design
3. ✅ Test all preset scenarios
4. ✅ Experiment with different patient states
5. ✅ Review agent responses and reasoning
6. ✅ Prepare demo presentation

---

## Support

**Issues**: See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

**Documentation**: Check `docs/` directory

**Contact**: Create GitHub issue or contact team

---

*Last Updated: 2025-11-19*
*Setup Guide Version: 1.0.0*
