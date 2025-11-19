# Pediatric Ambient Control System - Backend

FastAPI backend with Vertex AI multi-agent orchestration for intelligent control of lighting and music in pediatric patient rooms.

## 🎯 Overview

This backend service provides:
- **Multi-Agent Orchestration**: 4 specialized AI agents using Google Vertex AI and Gemini 2.5
- **State Validation**: Physiologically accurate heart rate and movement correlation
- **Music Integration**: Hybrid Spotify metadata + YouTube playback
- **RESTful API**: Clean FastAPI endpoints for frontend integration
- **Type Safety**: Full Pydantic v2 data models with validation

## 📋 Prerequisites

### Required
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Google Cloud Account** - [Sign up](https://cloud.google.com)
- **GCP Project with Billing Enabled**

### Optional (Recommended)
- **Spotify Developer Account** - [Dashboard](https://developer.spotify.com/dashboard)
- **YouTube API Key** - [GCP Console](https://console.cloud.google.com/apis/credentials)

## 🚀 Quick Start

### 1. Clone and Navigate
```bash
cd hackathon-patient-ambient/backend
```

### 2. Set Up Python Environment
```bash
# Create virtual environment
python3.11 -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
# Install production dependencies
pip install -r requirements.txt

# For development (includes testing tools)
pip install -r requirements.txt -r requirements-dev.txt
```

### 4. Configure GCP

#### Option A: Application Default Credentials (Recommended for local development)
```bash
# Install gcloud CLI: https://cloud.google.com/sdk/docs/install
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

#### Option B: Service Account Key (Production)
```bash
# Create service account in GCP Console
# Download JSON key file
# Set path in .env file
```

### 5. Enable Required GCP APIs
```bash
gcloud services enable aiplatform.googleapis.com
gcloud services enable cloudrun.googleapis.com
```

### 6. Configure Environment Variables
```bash
# Copy example file
cp ../.env.example ../.env

# Edit with your values
nano ../.env  # or use your preferred editor
```

**Minimum Required Configuration:**
```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1
```

### 7. Verify Configuration
```bash
python config.py
```

You should see:
```
✓ Configuration is valid!
✓ All checks passed! You're ready to start the application.
```

### 8. Run Development Server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

## 📚 Detailed Setup Instructions

### GCP Project Setup

#### 1. Create GCP Project
1. Go to [GCP Console](https://console.cloud.google.com)
2. Click "Select a project" → "New Project"
3. Enter project name: `pediatric-ambient-system`
4. Copy the **Project ID** (not the name!)
5. Link billing account

#### 2. Enable APIs
```bash
# Set your project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable \
    aiplatform.googleapis.com \
    cloudrun.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com \
    youtube.googleapis.com
```

Or enable via Console:
- [Vertex AI API](https://console.cloud.google.com/apis/library/aiplatform.googleapis.com)
- [Cloud Run API](https://console.cloud.google.com/apis/library/run.googleapis.com)

#### 3. Set Up Authentication

**For Local Development:**
```bash
gcloud auth application-default login
```

**For Production (Service Account):**
1. Go to [IAM & Admin > Service Accounts](https://console.cloud.google.com/iam-admin/serviceaccounts)
2. Click "Create Service Account"
3. Name: `pediatric-ambient-sa`
4. Grant roles:
   - Vertex AI User
   - Cloud Run Invoker
   - Secret Manager Secret Accessor
5. Click "Create Key" → JSON
6. Save as `service-account-key.json`
7. Add to `.env`:
   ```env
   GCP_SERVICE_ACCOUNT_KEY=/path/to/service-account-key.json
   ```

### Music API Setup (Optional)

#### Spotify API
1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Click "Create App"
3. Fill in details:
   - App name: `Pediatric Ambient System`
   - Redirect URI: `http://localhost:8000/callback`
4. Copy **Client ID** and **Client Secret**
5. Add to `.env`:
   ```env
   SPOTIFY_CLIENT_ID=your_client_id
   SPOTIFY_CLIENT_SECRET=your_client_secret
   ```

#### YouTube Data API
1. Go to [GCP Credentials](https://console.cloud.google.com/apis/credentials)
2. Click "Create Credentials" → "API Key"
3. Copy the API key
4. Click "Restrict Key":
   - API restrictions: YouTube Data API v3
   - Application restrictions: None (for development)
5. Add to `.env`:
   ```env
   YOUTUBE_API_KEY=your_api_key
   ```

## 🏗️ Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration management (Pydantic Settings)
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
│
├── agents/                # AI agent implementations
│   ├── __init__.py
│   ├── maestro.py         # Orchestrator agent
│   ├── safety_monitor.py  # State validation agent
│   ├── environment_agent.py  # Lighting decisions
│   └── music_therapist.py    # Music selection
│
├── services/              # Business logic layer
│   ├── __init__.py
│   ├── vertex_ai_service.py  # Vertex AI wrapper
│   ├── music_service.py      # Spotify + YouTube integration
│   ├── state_manager.py      # State validation
│   └── logging_service.py    # Data logging
│
├── models/                # Data models
│   ├── __init__.py
│   ├── schemas.py         # Pydantic models
│   └── enums.py          # Enumerations
│
├── api/                   # API layer
│   ├── __init__.py
│   ├── routes.py          # Endpoint definitions
│   └── dependencies.py    # Dependency injection
│
├── data/                  # Static data
│   └── music_database.json  # Curated music library
│
└── tests/                 # Test suite
    ├── conftest.py        # Pytest fixtures
    ├── test_state_manager.py
    ├── test_agents.py
    ├── test_music_service.py
    └── test_api.py
```

## 🔧 Configuration Reference

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GCP_PROJECT_ID` | ✅ | - | Your GCP project ID |
| `GCP_REGION` | ✅ | `us-central1` | GCP region for Vertex AI |
| `GCP_SERVICE_ACCOUNT_KEY` | ❌ | None | Path to service account JSON |
| `VERTEX_AI_MODEL` | ❌ | `gemini-2.5-pro` | Gemini model name |
| `VERTEX_AI_TIMEOUT` | ❌ | `10` | API timeout (seconds) |
| `VERTEX_AI_MAX_RETRIES` | ❌ | `3` | Retry attempts |
| `VERTEX_AI_TEMPERATURE` | ❌ | `0.7` | Response creativity (0.0-2.0) |
| `SPOTIFY_CLIENT_ID` | ❌ | None | Spotify API client ID |
| `SPOTIFY_CLIENT_SECRET` | ❌ | None | Spotify API secret |
| `YOUTUBE_API_KEY` | ❌ | None | YouTube Data API key |
| `ENVIRONMENT` | ❌ | `dev` | Environment: dev/staging/prod |
| `DEBUG` | ❌ | `True` | Enable debug mode |
| `LOG_LEVEL` | ❌ | `INFO` | Logging level |
| `HOST` | ❌ | `0.0.0.0` | Server host |
| `PORT` | ❌ | `8000` | Server port |
| `CORS_ORIGINS` | ❌ | `http://localhost:3000,...` | Allowed origins |

### Configuration Validation

The system validates configuration at startup. If required variables are missing:
```bash
python config.py
```

Output:
```
✗ Configuration validation failed!
Missing or invalid environment variables:
  • GCP_PROJECT_ID: Field required

Please check your .env file or environment variables.
See .env.example for required variables.
```

## 🧪 Testing

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_state_manager.py -v
```

### Run with Coverage
```bash
pytest --cov=. --cov-report=html
```

View coverage report:
```bash
open htmlcov/index.html
```

### Test Configuration
```bash
python config.py
```

## 🐛 Troubleshooting

### Configuration Issues

**Error: `GCP_PROJECT_ID` field required**
```bash
# Solution: Set in .env file
echo "GCP_PROJECT_ID=your-project-id" >> ../.env
```

**Error: Service account key file not found**
```bash
# Solution 1: Use application default credentials
gcloud auth application-default login

# Solution 2: Fix path in .env
GCP_SERVICE_ACCOUNT_KEY=/absolute/path/to/key.json
```

### API Issues

**Error: 403 Forbidden - Vertex AI API**
```bash
# Solution: Enable the API
gcloud services enable aiplatform.googleapis.com
```

**Error: Permission denied**
```bash
# Solution: Grant required roles
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
    --member="serviceAccount:YOUR_SA@PROJECT.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"
```

### Dependency Issues

**Error: `no module named 'google.cloud'`**
```bash
# Solution: Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

**Error: Python version mismatch**
```bash
# Solution: Use Python 3.11+
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Common Issues

**Port already in use**
```bash
# Find process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn main:app --port 8001
```

**CORS errors from frontend**
```bash
# Add frontend URL to .env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## 📖 API Documentation

Once the server is running, view interactive API docs:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🔒 Security Best Practices

### Development
- ✅ Use `.env` file for secrets
- ✅ Never commit `.env` to git
- ✅ Use application default credentials
- ✅ Set `DEBUG=True` for verbose logging

### Production
- ✅ Use Secret Manager for secrets
- ✅ Use service accounts with minimal permissions
- ✅ Set `DEBUG=False`
- ✅ Enable Cloud Armor
- ✅ Use VPC Service Controls
- ✅ Rotate API keys regularly
- ✅ Monitor API quotas and costs

## 📊 Monitoring & Logging

### View Logs (Local)
```bash
# Logs are written to stdout
tail -f logs/app.log
```

### View Logs (Cloud Run)
```bash
gcloud logs read --project=YOUR_PROJECT_ID --service=backend --limit=50
```

### Monitoring Dashboard
- [Cloud Console Logging](https://console.cloud.google.com/logs)
- [Vertex AI Monitoring](https://console.cloud.google.com/vertex-ai/monitoring)

## 🚢 Deployment

See `deployment/README.md` for deployment instructions.

**Quick Deploy to Cloud Run:**
```bash
cd ../deployment
./backend-deploy.sh
```

## 🤝 Development Workflow

### Code Quality
```bash
# Format code
black .

# Lint
ruff check .

# Type checking
mypy .

# Run all checks
black . && ruff check . && mypy . && pytest
```

### Git Workflow
```bash
# Create feature branch
git checkout -b feature/agent-implementation

# Commit changes
git add .
git commit -m "feat: implement maestro agent"

# Push
git push origin feature/agent-implementation
```

## 📞 Support

### Resources
- [Project Documentation](../docs/)
- [CLAUDE.md](../CLAUDE.md) - Full project specification
- [Vertex AI Docs](https://cloud.google.com/vertex-ai/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com/)

### Common Commands Cheat Sheet

```bash
# Activate environment
source venv/bin/activate

# Run development server
uvicorn main:app --reload

# Run tests
pytest

# View configuration
python config.py

# Install new dependency
pip install package-name
pip freeze > requirements.txt

# Format and lint
black . && ruff check .

# Deploy
cd ../deployment && ./backend-deploy.sh
```

## ✅ Verification Checklist

Before starting development, verify:

- [ ] Python 3.11+ installed: `python --version`
- [ ] Virtual environment created: `source venv/bin/activate`
- [ ] Dependencies installed: `pip list | grep fastapi`
- [ ] GCP project created and billing enabled
- [ ] Required APIs enabled: `gcloud services list --enabled`
- [ ] Authentication configured: `gcloud auth list`
- [ ] `.env` file created and populated
- [ ] Configuration validates: `python config.py`
- [ ] Server starts: `uvicorn main:app --reload`
- [ ] API docs accessible: http://localhost:8000/docs
- [ ] Tests pass: `pytest`

---

**Status**: ✅ Ready for Phase 1 (Backend Development)
**Last Updated**: 2024-11-18
**Maintained by**: Agent 0 (Project Setup & Configuration Specialist)
