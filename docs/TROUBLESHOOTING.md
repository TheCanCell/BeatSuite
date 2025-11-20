# BeatSuite Troubleshooting Guide

Comprehensive troubleshooting guide for common issues and their solutions.

---

## Table of Contents

- [Quick Diagnostics](#quick-diagnostics)
- [Backend Issues](#backend-issues)
- [Frontend Issues](#frontend-issues)
- [Integration Issues](#integration-issues)
- [Google Cloud Issues](#google-cloud-issues)
- [AI Agent Issues](#ai-agent-issues)
- [Performance Issues](#performance-issues)
- [Deployment Issues](#deployment-issues)
- [Common Error Messages](#common-error-messages)
- [Debugging Strategies](#debugging-strategies)
- [FAQ](#faq)

---

## Quick Diagnostics

### Health Check Checklist

Run these commands to quickly diagnose system health:

```bash
# Backend health
curl http://localhost:8000/health

# Frontend status (should open browser)
curl -I http://localhost:3000

# GCP authentication
gcloud auth list

# Python version
python --version  # Should be 3.11+

# Node version
node --version  # Should be 16+

# Environment variables
cd backend && cat .env | grep -v "^#"
cd frontend && cat .env | grep -v "^#"
```

### System Status Quick Check

```bash
# Check if processes are running
lsof -i :8000  # Backend should be here
lsof -i :3000  # Frontend should be here

# Check logs
tail -f backend/logs/app.log  # If logging to file
```

---

## Backend Issues

### Issue: Backend Won't Start

**Symptoms**:
```
Error: Address already in use
CRITICAL: Could not bind to port 8000
```

**Diagnosis**:
```bash
lsof -i :8000
# Shows process using port 8000
```

**Solutions**:

**Option 1: Kill existing process**
```bash
lsof -ti :8000 | xargs kill -9
```

**Option 2: Use different port**
```bash
uvicorn main:app --reload --port 8001
```

**Option 3: Find and stop old uvicorn**
```bash
ps aux | grep uvicorn
kill <PID>
```

---

### Issue: Module Not Found Errors

**Symptoms**:
```python
ModuleNotFoundError: No module named 'fastapi'
ImportError: cannot import name 'Config' from 'config'
```

**Diagnosis**:
```bash
# Check if venv is activated
which python  # Should show path in venv/

# Check installed packages
pip list | grep fastapi
```

**Solutions**:

**Solution 1: Activate virtual environment**
```bash
# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

# Verify
which python  # Should show venv path
```

**Solution 2: Reinstall dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

**Solution 3: Recreate virtual environment**
```bash
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

### Issue: Environment Variables Not Loading

**Symptoms**:
```python
KeyError: 'GCP_PROJECT_ID'
Configuration error: Missing required environment variable
```

**Diagnosis**:
```bash
# Check if .env file exists
ls -la .env

# Check if variables are set
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GCP_PROJECT_ID'))"
```

**Solutions**:

**Solution 1: Create .env file**
```bash
cp .env.example .env
nano .env  # Edit with your values
```

**Solution 2: Check .env syntax**
```bash
# CORRECT
GCP_PROJECT_ID=my-project-123

# INCORRECT (no quotes needed)
GCP_PROJECT_ID="my-project-123"  # Remove quotes

# INCORRECT (no spaces around =)
GCP_PROJECT_ID = my-project-123  # Remove spaces
```

**Solution 3: Verify config loading**
```python
# Add debug logging in config.py
from dotenv import load_dotenv
load_dotenv(verbose=True)  # Shows what's loaded
```

---

### Issue: Pydantic Validation Errors

**Symptoms**:
```json
{
  "detail": [
    {
      "loc": ["body", "age_group"],
      "msg": "value is not a valid enumeration member",
      "type": "type_error.enum"
    }
  ]
}
```

**Cause**: Invalid enum value sent in request

**Solutions**:

**Check valid values**:
```python
# Valid age_group values
"0-1", "1-3", "3-7", "7-10", "10-15"

# Valid heart_rate values
"40-50", "50-70", "70-90", "90-110", "110-130"

# Valid movement values
"M1", "M2", "M3", "M4", "M5"

# Valid medical_context values
"typical", "anxiety", "post_surgery", "pain", "nausea", "insomnia", "agitation"
```

**Example correct request**:
```bash
curl -X POST http://localhost:8000/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "age_group": "3-7",
    "heart_rate": "70-90",
    "movement": "M3",
    "medical_context": "anxiety"
  }'
```

---

### Issue: State Validation Failures

**Symptoms**:
```json
{
  "is_valid": false,
  "message": "Invalid state: HR bin 0 (40-50 BPM) and Movement bin 4 (M5) must be within ±1 bin"
}
```

**Cause**: HR-movement correlation rule violated

**Understanding the Rule**:
```
Heart Rate Bins:
BIN 0: 40-50 BPM
BIN 1: 50-70 BPM
BIN 2: 70-90 BPM
BIN 3: 90-110 BPM
BIN 4: 110-130 BPM

Movement Bins:
M1 = BIN 0
M2 = BIN 1
M3 = BIN 2
M4 = BIN 3
M5 = BIN 4

Rule: |HR_BIN - MOVEMENT_BIN| <= 1
```

**Valid Combinations**:
```
HR 40-50 (BIN 0) ✅ M1 (BIN 0), M2 (BIN 1)
HR 50-70 (BIN 1) ✅ M1 (BIN 0), M2 (BIN 1), M3 (BIN 2)
HR 70-90 (BIN 2) ✅ M1 (BIN 0), M2 (BIN 1), M3 (BIN 2), M4 (BIN 3)
HR 90-110 (BIN 3) ✅ M2 (BIN 1), M3 (BIN 2), M4 (BIN 3), M5 (BIN 4)
HR 110-130 (BIN 4) ✅ M3 (BIN 2), M4 (BIN 3), M5 (BIN 4)
```

**Invalid Combinations**:
```
HR 40-50 (BIN 0) ❌ M3, M4, M5 (difference > 1)
HR 110-130 (BIN 4) ❌ M1, M2 (difference > 1)
```

---

## Frontend Issues

### Issue: Frontend Won't Start

**Symptoms**:
```
Error: EADDRINUSE: address already in use :::3000
```

**Solutions**:

**Option 1: Kill process on port 3000**
```bash
# macOS/Linux
lsof -ti :3000 | xargs kill -9

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Option 2: Use different port**
```bash
PORT=3001 npm start
```

**Option 3: Set in package.json**
```json
{
  "scripts": {
    "start": "PORT=3001 react-scripts start"
  }
}
```

---

### Issue: Module Build Failed / Dependency Errors

**Symptoms**:
```
Module not found: Can't resolve 'react'
Failed to compile due to missing dependencies
```

**Solutions**:

**Solution 1: Clear cache and reinstall**
```bash
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Solution 2: Check Node version**
```bash
node --version  # Should be >= 16.0.0

# If wrong version, use nvm
nvm install 16
nvm use 16
```

**Solution 3: Reinstall specific package**
```bash
npm uninstall react react-dom
npm install react@18.2.0 react-dom@18.2.0
```

---

### Issue: Environment Variables Not Available

**Symptoms**:
```javascript
console.log(process.env.REACT_APP_API_URL);  // undefined
```

**Cause**: React environment variables must be prefixed with `REACT_APP_`

**Solutions**:

**Solution 1: Check .env file**
```bash
# .env
REACT_APP_API_URL=http://localhost:8000  ✅ Correct
API_URL=http://localhost:8000  ❌ Wrong (missing REACT_APP_)
```

**Solution 2: Restart development server**
```bash
# Environment variables are loaded at startup
# Changes to .env require restart
npm start
```

**Solution 3: Check .env file location**
```bash
# .env should be in frontend/ directory
frontend/
├── .env  ✅ Correct
├── src/
└── public/

# NOT in src/
frontend/
└── src/
    └── .env  ❌ Wrong location
```

---

### Issue: Tailwind Styles Not Applying

**Symptoms**:
- Components appear unstyled
- Tailwind classes not working
- Plain HTML appearance

**Diagnosis**:
```bash
# Check if Tailwind is installed
npm list tailwindcss

# Check if postcss is configured
ls postcss.config.js

# Check if index.css imports Tailwind
cat src/index.css | grep "@tailwind"
```

**Solutions**:

**Solution 1: Verify Tailwind imports in index.css**
```css
/* src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;
```

**Solution 2: Check tailwind.config.js content paths**
```javascript
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",  // ✅ Correct
    "./public/index.html"
  ],
  // ...
}
```

**Solution 3: Reinstall Tailwind**
```bash
npm uninstall tailwindcss autoprefixer postcss
npm install -D tailwindcss@3.4.0 autoprefixer@10.4.16 postcss@8.4.32
```

**Solution 4: Clear cache and rebuild**
```bash
rm -rf node_modules/.cache
npm start
```

---

### Issue: React Component Errors

**Symptoms**:
```
Error: Invalid hook call
TypeError: Cannot read property 'useState' of undefined
```

**Solutions**:

**Solution 1: Check React version mismatch**
```bash
npm list react
npm list react-dom

# Versions should match
# If different, reinstall
npm install react@18.2.0 react-dom@18.2.0
```

**Solution 2: Check for duplicate React**
```bash
npm ls react
# Should show only one version
```

**Solution 3: Hooks usage**
```javascript
// ✅ Correct - Top level of component
function MyComponent() {
  const [state, setState] = useState(null);
  return <div>{state}</div>;
}

// ❌ Wrong - Inside condition
function MyComponent() {
  if (condition) {
    const [state, setState] = useState(null);  // Error!
  }
}
```

---

## Integration Issues

### Issue: CORS Errors

**Symptoms**:
```
Access to fetch at 'http://localhost:8000/orchestrate' from origin 'http://localhost:3000'
has been blocked by CORS policy
```

**Diagnosis**:
```bash
# Check backend CORS configuration
grep -r "CORSMiddleware" backend/

# Check frontend API URL
grep REACT_APP_API_URL frontend/.env
```

**Solutions**:

**Solution 1: Update backend CORS origins**
```python
# backend/main.py
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost:3000",  # Add frontend origin
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Solution 2: Check frontend URL matches**
```env
# frontend/.env
REACT_APP_API_URL=http://localhost:8000  # No trailing slash
```

**Solution 3: Restart both services**
```bash
# Backend changes require restart
# Even with --reload, CORS middleware may need full restart
```

---

### Issue: API Requests Failing

**Symptoms**:
```
Network Error
Failed to fetch
ERR_CONNECTION_REFUSED
```

**Diagnosis**:
```bash
# Check if backend is running
curl http://localhost:8000/health

# Check frontend API URL
console.log(process.env.REACT_APP_API_URL);  # In browser console
```

**Solutions**:

**Solution 1: Verify backend is running**
```bash
lsof -i :8000  # Should show uvicorn process
```

**Solution 2: Check firewall/antivirus**
```bash
# Temporarily disable firewall (macOS)
sudo pfctl -d

# Re-enable after testing
sudo pfctl -e
```

**Solution 3: Check API URL**
```javascript
// Browser console (F12)
console.log(process.env.REACT_APP_API_URL);
// Should be: http://localhost:8000
```

---

### Issue: Request Timeout

**Symptoms**:
```json
{
  "detail": "Request timeout. The server took too long to respond.",
  "status_code": 408
}
```

**Cause**: AI agent processing taking >30 seconds

**Solutions**:

**Solution 1: Increase timeout in frontend**
```env
# frontend/.env
REACT_APP_API_TIMEOUT=60000  # 60 seconds
```

**Solution 2: Use Gemini Flash instead of Pro**
```env
# backend/.env
GEMINI_MODEL=gemini-2.0-flash-exp  # Faster model
```

**Solution 3: Check Vertex AI quotas**
```bash
gcloud services list --enabled | grep aiplatform
```

---

## Google Cloud Issues

### Issue: Authentication Errors

**Symptoms**:
```
google.auth.exceptions.DefaultCredentialsError: Could not automatically determine credentials
```

**Solutions**:

**Solution 1: Check service account key**
```bash
# Verify file exists
ls -la backend/service-account-key.json

# Verify .env points to it
grep GOOGLE_APPLICATION_CREDENTIALS backend/.env
```

**Solution 2: Use gcloud auth**
```bash
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID

# Then remove/comment out in .env
# GOOGLE_APPLICATION_CREDENTIALS=...
```

**Solution 3: Verify service account roles**
```bash
# Get service account email from JSON key
SERVICE_ACCOUNT=$(cat service-account-key.json | grep client_email | cut -d'"' -f4)

# Check roles
gcloud projects get-iam-policy YOUR_PROJECT_ID \
  --flatten="bindings[].members" \
  --format="table(bindings.role)" \
  --filter="bindings.members:$SERVICE_ACCOUNT"

# Should include:
# - roles/aiplatform.user
# - roles/ml.developer
```

---

### Issue: Vertex AI API Not Enabled

**Symptoms**:
```
google.api_core.exceptions.PermissionDenied: 403 Vertex AI API has not been used in project
```

**Solutions**:

**Solution 1: Enable API**
```bash
gcloud services enable aiplatform.googleapis.com

# Verify
gcloud services list --enabled | grep aiplatform
```

**Solution 2: Check project ID**
```bash
# Verify correct project is set
gcloud config get-value project

# Set correct project
gcloud config set project YOUR_PROJECT_ID
```

---

### Issue: Quota Exceeded

**Symptoms**:
```
google.api_core.exceptions.ResourceExhausted: 429 Quota exceeded
```

**Solutions**:

**Solution 1: Check current usage**
```bash
# View quotas in console
open https://console.cloud.google.com/iam-admin/quotas

# Search for: Vertex AI API
```

**Solution 2: Request quota increase**
1. Go to Quotas page
2. Filter for "Vertex AI"
3. Select quota
4. Click "Edit Quotas"
5. Enter new limit
6. Submit request

**Solution 3: Implement caching**
```python
# Cache agent responses for identical requests
from functools import lru_cache

@lru_cache(maxsize=100)
def orchestrate_cached(patient_state_tuple):
    # Convert from tuple back to dict
    return orchestrate(dict(patient_state_tuple))
```

---

## AI Agent Issues

### Issue: AI Agent Timeout

**Symptoms**:
```
Timeout waiting for AI agent response
asyncio.TimeoutError
```

**Solutions**:

**Solution 1: Increase agent timeout**
```env
# backend/.env
AGENT_TIMEOUT=60  # Increase from 30 to 60 seconds
```

**Solution 2: Use faster model**
```env
GEMINI_MODEL=gemini-2.0-flash-exp  # Instead of pro
```

**Solution 3: Simplify prompts**
```python
# Reduce prompt complexity
# Shorter examples
# Fewer instructions
```

---

### Issue: Low-Quality AI Responses

**Symptoms**:
- Generic recommendations
- Incorrect therapeutic reasoning
- Inconsistent responses

**Solutions**:

**Solution 1: Improve system prompts**
```python
# Add more specific examples
# Include medical context
# Add reasoning requirements
```

**Solution 2: Adjust temperature**
```python
# Lower temperature for more consistent responses
generation_config = {
    "temperature": 0.5,  # Instead of 0.7
    "top_p": 0.9,
    "max_output_tokens": 1024
}
```

**Solution 3: Use Pro model**
```env
GEMINI_MODEL=gemini-2.0-pro-exp  # Higher quality
```

---

### Issue: Agent Returns Invalid JSON

**Symptoms**:
```
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes
```

**Solutions**:

**Solution 1: Add JSON schema to prompt**
```python
prompt = f"""
Return ONLY valid JSON matching this schema:
{{
  "color": "#RRGGBB",
  "lux": 0-1000,
  "reasoning": "string"
}}

Patient state: {patient_state}
"""
```

**Solution 2: Parse with error handling**
```python
import json
import re

def extract_json(response_text):
    # Try direct parse
    try:
        return json.loads(response_text)
    except:
        # Extract JSON from markdown code blocks
        match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if match:
            return json.loads(match.group(1))
        raise ValueError("No valid JSON found")
```

---

## Performance Issues

### Issue: Slow API Responses

**Symptoms**:
- Responses taking >10 seconds
- Frontend shows loading spinner for too long

**Diagnosis**:
```bash
# Add timing logs
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:8000/orchestrate

# curl-format.txt:
#   time_total: %{time_total}
```

**Solutions**:

**Solution 1: Profile backend**
```python
import time

start = time.time()
result = await maestro_agent.orchestrate(patient_state)
elapsed = time.time() - start
print(f"Orchestration took {elapsed:.2f}s")
```

**Solution 2: Parallel agent execution**
```python
import asyncio

# ✅ Good - Parallel execution
results = await asyncio.gather(
    safety_agent.validate(state),
    environment_agent.decide(state),
    music_agent.select(state)
)

# ❌ Bad - Sequential execution
safety = await safety_agent.validate(state)
env = await environment_agent.decide(state)
music = await music_agent.select(state)
```

**Solution 3: Use faster Gemini model**
```env
GEMINI_MODEL=gemini-2.0-flash-exp  # Much faster
```

---

### Issue: High Memory Usage

**Symptoms**:
```
MemoryError
Process killed (OOM)
```

**Solutions**:

**Solution 1: Limit concurrent requests**
```python
# Add semaphore for concurrency control
semaphore = asyncio.Semaphore(5)  # Max 5 concurrent

async def orchestrate_with_limit(state):
    async with semaphore:
        return await orchestrate(state)
```

**Solution 2: Clear caches**
```python
# If using lru_cache
orchestrate_cached.cache_clear()
```

**Solution 3: Increase Cloud Run memory**
```bash
gcloud run deploy beatsuite-backend \
  --memory 4Gi  # Increase from 2Gi
```

---

## Deployment Issues

### Issue: Cloud Run Deployment Fails

**Symptoms**:
```
ERROR: (gcloud.run.deploy) Cloud Run error: Container failed to start
```

**Diagnosis**:
```bash
# Check logs
gcloud run services logs read beatsuite-backend \
  --region us-central1 \
  --limit 50
```

**Solutions**:

**Solution 1: Test Docker image locally**
```bash
docker build -t test-image .
docker run -p 8000:8000 \
  -e GCP_PROJECT_ID=YOUR_PROJECT_ID \
  test-image
```

**Solution 2: Check environment variables**
```bash
gcloud run services describe beatsuite-backend \
  --region us-central1 \
  --format yaml

# Verify env vars are set
```

**Solution 3: Check health endpoint**
```python
# Ensure /health endpoint exists
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

---

### Issue: Firebase Deployment Fails

**Symptoms**:
```
Error: HTTP Error: 403, Permission denied
```

**Solutions**:

**Solution 1: Re-authenticate**
```bash
firebase logout
firebase login
```

**Solution 2: Check Firebase project**
```bash
firebase use --add
# Select correct project
```

**Solution 3: Verify build directory**
```bash
# Should have build/ directory
ls -la build/

# If missing
npm run build
```

---

## Common Error Messages

### Backend Error Messages

#### "State validation failed"
**Cause**: HR-movement correlation violated
**Fix**: See [State Validation Failures](#issue-state-validation-failures)

#### "Vertex AI service unavailable"
**Cause**: Cannot connect to Vertex AI
**Fix**: Check authentication, API enabled, quotas

#### "Invalid enum value"
**Cause**: Wrong patient state value
**Fix**: Use correct enum values (see API.md)

### Frontend Error Messages

#### "Backend API Unavailable"
**Cause**: Cannot connect to backend
**Fix**: Start backend, check CORS, verify URL

#### "Network Error"
**Cause**: Backend not running or wrong URL
**Fix**: Verify backend is on port 8000

#### "Invalid hook call"
**Cause**: React hooks used incorrectly
**Fix**: Check hook usage rules

---

## Debugging Strategies

### Backend Debugging

**Add debug logging**:
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug(f"Patient state: {patient_state}")
logger.debug(f"Validation result: {result}")
```

**Use interactive debugger**:
```python
import pdb; pdb.set_trace()  # Breakpoint
```

**Test endpoints with curl**:
```bash
curl -v http://localhost:8000/orchestrate \
  -H "Content-Type: application/json" \
  -d '{"age_group":"3-7","heart_rate":"70-90","movement":"M3","medical_context":"typical"}'
```

### Frontend Debugging

**Browser DevTools**:
```javascript
// Console tab
console.log('API Response:', data);
console.table(activities);

// Network tab
// Filter: XHR
// Inspect request/response
```

**React DevTools**:
```bash
# Install extension
# Chrome: React Developer Tools
# Firefox: React DevTools

# Inspect component state
# Check props
# View component tree
```

---

## FAQ

### Q: Why is orchestration taking so long?

**A**: AI agents make multiple Gemini API calls, which can take 2-10 seconds each. Use `gemini-2.0-flash-exp` for faster responses.

### Q: Can I use this without Google Cloud?

**A**: Currently, no. The system requires Vertex AI. Future versions may support other LLM providers.

### Q: How do I add new preset scenarios?

**A**: Edit `frontend/src/components/PresetButtons.jsx` and add new preset objects to the `presets` array.

### Q: Can I customize the music database?

**A**: Yes, edit `backend/data/music_database.json` with your own tracks.

### Q: Why are my changes not appearing?

**A**:
- Backend: Check if uvicorn `--reload` is enabled
- Frontend: React dev server auto-reloads, but you may need to clear browser cache

### Q: How do I enable production logging?

**A**: Configure Cloud Logging in backend and use `logging` module:
```python
import logging
from google.cloud import logging as cloud_logging

client = cloud_logging.Client()
client.setup_logging()
```

---

## Getting Help

If you've tried all solutions and still have issues:

1. **Check logs**: Backend logs, frontend console, Cloud logs
2. **Search issues**: GitHub repository issues page
3. **Create issue**: Provide:
   - Error message (full stack trace)
   - Steps to reproduce
   - Environment (OS, Python/Node version, etc.)
   - What you've already tried
4. **Contact**: beatsuite-support@example.com

---

*Last Updated: 2025-11-19*
*Troubleshooting Guide Version: 1.0.0*
