# Pediatric Ambient Control System
## AI-Driven Light & Music System for Children's Hospital Rooms

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://react.dev/)
[![GCP](https://img.shields.io/badge/GCP-Vertex%20AI-orange.svg)](https://cloud.google.com/vertex-ai)

> **Google Hackathon Project** - Multi-agent AI system using Vertex AI and Gemini 2.5 to create intelligent ambient environments for pediatric patients

---

## 🎯 Project Overview

An AI-driven system that intelligently controls light and music in pediatric patient rooms using **multi-agent orchestration**. The system analyzes patient state (age, heart rate, movement, medical context) and generates appropriate ambient conditions to support healing and comfort.

### Key Features

✨ **Multi-Agent AI System**
- 4 specialized agents using Google Vertex AI and Gemini 2.5
- Maestro agent orchestrates Safety, Environment, and Music specialists
- Function calling for structured decision-making

🏥 **Medical Intelligence**
- Validates heart rate and movement correlation
- Detects sleep patterns (10-minute rule)
- Age-appropriate content selection (0-15 years)
- Medical context awareness (anxiety, post-surgery, etc.)

💡 **Smart Lighting**
- Dynamic color and brightness control
- Smooth transitions (2-3 second durations)
- Color psychology principles (calming warm, energizing cool)
- Real-time 3D visualization

🎵 **Music Therapy**
- Hybrid Spotify metadata + YouTube playback
- Age and state-appropriate song selection
- Energy level matching
- Therapeutic tagging system

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  StateController │ LampVisualizer │ MusicPlayer │ Presets   │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API
┌────────────────────────┴────────────────────────────────────┐
│                      Backend (FastAPI)                       │
│  State Validation │ API Routes │ Music Service              │
└────────────────────────┬────────────────────────────────────┘
                         │ Agent Orchestration
┌────────────────────────┴────────────────────────────────────┐
│                 Vertex AI Multi-Agent System                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Maestro Agent (Orchestrator)            │   │
│  │                  Gemini 2.5 Pro                      │   │
│  └──────────┬──────────────┬───────────────┬───────────┘   │
│             │              │               │                 │
│  ┌──────────▼──┐  ┌───────▼────┐  ┌───────▼────────┐      │
│  │   Safety    │  │ Environment │  │     Music      │      │
│  │  Monitor    │  │    Agent    │  │   Therapist    │      │
│  └─────────────┘  └────────────┘  └────────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Prerequisites

### Required
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **Google Cloud Account** with billing enabled
- **Git** - [Download](https://git-scm.com/)

### Optional (Recommended)
- **Spotify Developer Account** - [Sign up](https://developer.spotify.com/)
- **YouTube API Key** - [Get key](https://console.cloud.google.com/apis/credentials)

---

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone <repository-url>
cd hackathon-patient-ambient
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../.env.example ../.env
# Edit .env with your GCP_PROJECT_ID

# Verify configuration
python config.py

# Run development server
uvicorn main:app --reload
```

Backend will be available at: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with backend URL

# Run development server
npm start
```

Frontend will be available at: `http://localhost:3000`

### 4. GCP Setup

```bash
# Install gcloud CLI: https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth application-default login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable APIs
gcloud services enable aiplatform.googleapis.com
```

---

## 📚 Documentation

- **[Setup Guide](backend/README.md)** - Detailed backend setup instructions
- **[API Documentation](docs/API.md)** - Complete API reference
- **[Architecture Guide](docs/ARCHITECTURE.md)** - System design and components
- **[CLAUDE.md](CLAUDE.md)** - Full project specification for AI agents
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Cloud Run and Firebase deployment

---

## 🎯 Core Components

### Backend (Python/FastAPI)
- **`backend/config.py`** - Configuration management with validation
- **`backend/agents/`** - 4 AI agents (Maestro, Safety, Environment, Music)
- **`backend/services/`** - Business logic (State, Music, Logging)
- **`backend/models/`** - Pydantic data models
- **`backend/api/`** - REST API endpoints

### Frontend (React)
- **`StateController`** - Patient state input controls
- **`LampVisualizer`** - 3D animated lamp with glow effects
- **`MusicPlayer`** - YouTube embedded player
- **`PresetButtons`** - Quick scenario selection
- **`ActivityLog`** - Data logging display

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest                          # Run all tests
pytest --cov=.                  # With coverage
pytest tests/test_agents.py -v  # Specific test file
```

### Frontend Tests
```bash
cd frontend
npm test                        # Run all tests
npm test -- --coverage          # With coverage
```

---

## 🎬 Demo Scenarios

### Preset Scenarios for Demo

1. **Sleeping Infant** (0-1 years)
   - HR: 40-50 bpm | Movement: M1 (minimal)
   - 🔵 Warm dim light (500 lux) + Lullaby

2. **Resting Toddler** (1-3 years)
   - HR: 50-70 bpm | Movement: M2 (light)
   - 🟡 Soft warm light (2000 lux) + Gentle melody

3. **Active Child** (7-10 years)
   - HR: 90-110 bpm | Movement: M4 (moderate)
   - 🟠 Bright colorful light (5000 lux) + Upbeat pop

4. **Anxious Teen** (10-15 years)
   - HR: 70-90 bpm | Movement: M2 | Context: Anxiety
   - 🔵 Calming blue light (3000 lux) + Lo-fi music

5. **Sleep Detection**
   - 10+ minutes of HR: 40-50 + M1
   - ⏰ Auto-fade to off over 15 minutes

---

## 🔧 Configuration

### Environment Variables

**Backend** (`.env`):
```env
# Required
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# Optional
VERTEX_AI_MODEL=gemini-2.5-pro
SPOTIFY_CLIENT_ID=your_spotify_id
SPOTIFY_CLIENT_SECRET=your_spotify_secret
YOUTUBE_API_KEY=your_youtube_key
```

**Frontend** (`.env`):
```env
REACT_APP_API_URL=http://localhost:8000
```

See `.env.example` for full configuration options.

---

## 🚢 Deployment

### Backend to Cloud Run
```bash
cd deployment
./backend-deploy.sh
```

### Frontend to Firebase
```bash
cd deployment
./frontend-deploy.sh
```

See [Deployment Guide](docs/DEPLOYMENT.md) for details.

---

## 📊 Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Vertex AI** - Google Cloud AI platform
- **Gemini 2.5** - Large language model
- **Pydantic v2** - Data validation
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **YouTube Player** - Video embedding

### Infrastructure
- **Cloud Run** - Backend hosting
- **Firebase Hosting** - Frontend hosting
- **Secret Manager** - Secrets management
- **Cloud Logging** - Observability

---

## 🤝 Development Workflow

### Code Quality
```bash
# Backend
cd backend
black .                 # Format
ruff check .            # Lint
mypy .                  # Type check
pytest                  # Test

# Frontend
cd frontend
npm run lint            # Lint
npm run format          # Format
npm test                # Test
```

### Git Workflow
```bash
git checkout -b feature/your-feature
git add .
git commit -m "feat: your feature description"
git push origin feature/your-feature
```

---

## 🎓 Learning Resources

- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [Gemini API Guide](https://ai.google.dev/docs)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)
- [React Documentation](https://react.dev/learn)
- [Music Therapy Research](https://www.musictherapy.org/)
- [Pediatric Heart Rate Norms](https://www.ncbi.nlm.nih.gov/books/NBK493192/)

---

## 📝 Project Structure

```
hackathon-patient-ambient/
├── backend/              # FastAPI backend
│   ├── agents/          # AI agents
│   ├── services/        # Business logic
│   ├── models/          # Data models
│   ├── api/             # REST endpoints
│   ├── data/            # Static data
│   ├── tests/           # Test suite
│   ├── config.py        # Configuration
│   ├── main.py          # Entry point
│   └── requirements.txt # Dependencies
│
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── services/    # API client
│   │   └── utils/       # Utilities
│   ├── public/          # Static assets
│   └── package.json     # Dependencies
│
├── deployment/          # Deployment scripts
│   ├── backend-deploy.sh
│   ├── frontend-deploy.sh
│   └── cloudbuild.yaml
│
├── docs/                # Documentation
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── DEPLOYMENT.md
│
├── .env.example         # Environment template
├── .gitignore           # Git ignore rules
├── CLAUDE.md            # AI agent instructions
└── README.md            # This file
```

---

## 🐛 Troubleshooting

### Common Issues

**Backend won't start**
```bash
# Check configuration
python backend/config.py

# Verify Python version
python --version  # Should be 3.11+

# Reinstall dependencies
pip install --force-reinstall -r backend/requirements.txt
```

**Frontend CORS errors**
```bash
# Add frontend URL to backend CORS_ORIGINS in .env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**GCP authentication issues**
```bash
# Re-authenticate
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

See [Backend README](backend/README.md#troubleshooting) for more solutions.

---

## 🎯 Success Criteria

- ✅ Multi-agent system responds in <8 seconds
- ✅ State validation prevents invalid combinations
- ✅ Lamp animations are smooth (60 FPS)
- ✅ All 5 preset scenarios work flawlessly
- ✅ Music plays via YouTube embed
- ✅ Sleep detection triggers 15-minute fade
- ✅ No crashes during live demo

---

## 📜 License

See [LICENSE](LICENSE) file for details.

---

## 👥 Team

This project was developed for the Google Cloud Hackathon using a multi-agent development approach with specialized AI coding agents for each component.

---

## 🎉 Hackathon Presentation

**Demo Flow** (5 minutes):
1. Introduction (30s) - Project overview
2. Architecture (1m) - Multi-agent system explanation
3. Live Demo (2m) - All 5 preset scenarios
4. Technical Highlights (1m) - Key innovations
5. Q&A (30s)

**Key Talking Points**:
- Multi-agent orchestration with Gemini 2.5
- Medical intelligence (HR-movement correlation)
- Real-time AI decision making
- Production-ready deployment on GCP

---

## 📞 Support

- **Documentation**: See `docs/` folder
- **Issues**: [GitHub Issues](issues)
- **Google Cloud**: [GCP Support](https://cloud.google.com/support)

---

**Status**: ✅ Phase 0 Complete - Ready for Development
**Last Updated**: 2024-11-18
**Next Phase**: Backend Development (Agent 1)

---

*Built with ❤️ for improving pediatric patient care using AI*
