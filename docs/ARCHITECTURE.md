# BeatSuite System Architecture

Complete technical architecture documentation for the Pediatric Ambient Control System.

---

## Table of Contents

- [System Overview](#system-overview)
- [Architecture Diagrams](#architecture-diagrams)
- [Component Details](#component-details)
- [Multi-Agent System](#multi-agent-system)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Deployment Architecture](#deployment-architecture)
- [Security & Privacy](#security--privacy)
- [Scalability](#scalability)
- [Future Enhancements](#future-enhancements)

---

## System Overview

BeatSuite is an AI-driven system that intelligently controls therapeutic lighting and music in pediatric patient rooms. It uses a multi-agent architecture powered by Google Vertex AI and Gemini 2.5 to analyze patient state and generate appropriate ambient conditions.

### Key Principles

1. **Safety First**: All patient states validated before orchestration
2. **AI-Driven**: Multi-agent system for intelligent decision-making
3. **Age-Appropriate**: Content tailored to patient age group
4. **Therapeutic**: Evidence-based music and light therapy
5. **Real-time**: Fast response times (<10 seconds)

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend (React)"
        UI[User Interface]
        API_Client[API Client]
    end

    subgraph "Backend (FastAPI)"
        Routes[API Routes]
        StateManager[State Manager]
        Maestro[Maestro Agent]
        Safety[Safety Monitor]
        Env[Environment Agent]
        Music[Music Therapist]
    end

    subgraph "External Services"
        Vertex[Vertex AI / Gemini 2.5]
        YouTube[YouTube API]
        Spotify[Spotify API]
    end

    UI --> API_Client
    API_Client --> Routes
    Routes --> StateManager
    StateManager --> Maestro
    Maestro --> Safety
    Maestro --> Env
    Maestro --> Music
    Safety --> Vertex
    Env --> Vertex
    Music --> Vertex
    Music --> Spotify
    Music --> YouTube
```

---

## Architecture Diagrams

### 1. System Architecture

```mermaid
graph LR
    subgraph "Client Layer"
        Browser[Web Browser]
    end

    subgraph "Frontend Layer (React + Tailwind)"
        App[App.jsx]
        Components[Components]
        Services[API Service]
    end

    subgraph "Backend Layer (FastAPI)"
        API[API Routes]
        Validation[State Validation]
        Orchestration[Orchestration Logic]
    end

    subgraph "Agent Layer (Vertex AI)"
        MaestroAgent[Maestro Agent<br/>Orchestrator]
        SafetyAgent[Safety Monitor<br/>Validator]
        EnvAgent[Environment Agent<br/>Lighting]
        MusicAgent[Music Therapist<br/>Song Selection]
    end

    subgraph "Data Layer"
        MusicDB[(Music Database<br/>JSON)]
        Config[(Configuration<br/>Enums)]
    end

    subgraph "External Services"
        GeminiAPI[Gemini 2.5 Pro/Flash]
        YouTubeAPI[YouTube Data API]
        SpotifyAPI[Spotify Web API]
    end

    Browser --> App
    App --> Components
    Components --> Services
    Services --> API
    API --> Validation
    Validation --> Orchestration
    Orchestration --> MaestroAgent
    MaestroAgent --> SafetyAgent
    MaestroAgent --> EnvAgent
    MaestroAgent --> MusicAgent
    SafetyAgent --> GeminiAPI
    EnvAgent --> GeminiAPI
    MusicAgent --> GeminiAPI
    MusicAgent --> MusicDB
    MusicAgent --> SpotifyAPI
    MusicAgent --> YouTubeAPI
    Validation --> Config
```

### 2. Request Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Maestro
    participant Safety
    participant Environment
    participant MusicTherapist
    participant VertexAI
    participant MusicAPI

    User->>Frontend: Select patient state
    Frontend->>Frontend: Validate HR-movement correlation
    Frontend->>Backend: POST /orchestrate
    Backend->>Backend: Validate request schema
    Backend->>Maestro: Orchestrate(patient_state)

    par Parallel Agent Execution
        Maestro->>Safety: validate_state()
        Safety->>VertexAI: Gemini API call
        VertexAI-->>Safety: Validation result
        Safety-->>Maestro: Safety response
    and
        Maestro->>Environment: decide_lighting()
        Environment->>VertexAI: Gemini API call
        VertexAI-->>Environment: Light parameters
        Environment-->>Maestro: Light response
    and
        Maestro->>MusicTherapist: select_music()
        MusicTherapist->>MusicAPI: Search tracks
        MusicAPI-->>MusicTherapist: Track metadata
        MusicTherapist->>VertexAI: Gemini API call
        VertexAI-->>MusicTherapist: Music selection
        MusicTherapist-->>Maestro: Music response
    end

    Maestro->>Maestro: Compile responses
    Maestro-->>Backend: Orchestration result
    Backend-->>Frontend: JSON response
    Frontend->>Frontend: Update UI components
    Frontend->>User: Display results
```

### 3. Multi-Agent Architecture

```mermaid
graph TD
    Input[Patient State Input]

    Input --> Maestro[Maestro Agent<br/>Orchestrator]

    Maestro --> Safety[Safety Monitor Agent]
    Maestro --> Environment[Environment Agent]
    Maestro --> MusicTherapist[Music Therapist Agent]

    Safety --> SafetyCheck{State Valid?}
    SafetyCheck -->|No| ErrorResponse[Error Response]
    SafetyCheck -->|Yes| Continue[Continue]

    Environment --> ColorPsych[Color Psychology]
    Environment --> LuxCalc[Lux Calculation]
    ColorPsych --> LightResult[Light Parameters]
    LuxCalc --> LightResult

    MusicTherapist --> AgeFilter[Age-Appropriate Filter]
    MusicTherapist --> EnergyMatch[Energy Level Matching]
    MusicTherapist --> ContextFilter[Medical Context Filter]
    AgeFilter --> MusicResult[Music Selection]
    EnergyMatch --> MusicResult
    ContextFilter --> MusicResult

    Continue --> Compile[Compile Results]
    LightResult --> Compile
    MusicResult --> Compile

    Compile --> Summary[Generate Summary]
    Summary --> Output[Orchestration Response]
```

### 4. Component Interaction Diagram

```mermaid
graph TB
    subgraph "Frontend Components"
        StateController[StateController<br/>Patient Input]
        PresetButtons[PresetButtons<br/>Quick Scenarios]
        LampVisualizer[LampVisualizer<br/>Light Display]
        MusicPlayer[MusicPlayer<br/>Music Playback]
        ActivityLog[ActivityLog<br/>History]
        LoadingSpinner[LoadingSpinner<br/>Loading State]
        ErrorBoundary[ErrorBoundary<br/>Error Handling]
    end

    subgraph "State Management (App.jsx)"
        AppState[Global State]
        OrchestrationHandler[handleOrchestrate]
        PresetHandler[handlePresetSelect]
        ExportHandler[handleExportLog]
    end

    subgraph "API Client"
        APIService[api.js]
        Interceptors[Request/Response<br/>Interceptors]
        RetryLogic[Retry Logic]
    end

    StateController --> OrchestrationHandler
    PresetButtons --> PresetHandler
    PresetHandler --> OrchestrationHandler

    OrchestrationHandler --> AppState
    AppState --> APIService
    APIService --> Interceptors
    Interceptors --> RetryLogic

    AppState --> LampVisualizer
    AppState --> MusicPlayer
    AppState --> ActivityLog
    AppState --> LoadingSpinner

    ErrorBoundary -.-> StateController
    ErrorBoundary -.-> LampVisualizer
    ErrorBoundary -.-> MusicPlayer
```

### 5. Deployment Architecture (Google Cloud)

```mermaid
graph TB
    subgraph "Client Devices"
        Desktop[Desktop Browser]
        Tablet[Tablet]
        Mobile[Mobile Browser]
    end

    subgraph "Firebase Hosting (Frontend)"
        CDN[Firebase CDN]
        StaticAssets[Static Assets<br/>HTML/CSS/JS]
    end

    subgraph "Google Cloud Run (Backend)"
        LoadBalancer[Cloud Load Balancer]
        Backend1[Backend Instance 1]
        Backend2[Backend Instance 2]
        BackendN[Backend Instance N]
    end

    subgraph "Vertex AI Platform"
        Gemini[Gemini 2.5 Models]
        AgentRuntime[Agent Runtime]
    end

    subgraph "External APIs"
        YouTube[YouTube API]
        Spotify[Spotify API]
    end

    subgraph "Monitoring & Logging"
        CloudLogging[Cloud Logging]
        CloudMonitoring[Cloud Monitoring]
    end

    Desktop --> CDN
    Tablet --> CDN
    Mobile --> CDN

    CDN --> StaticAssets
    StaticAssets --> LoadBalancer

    LoadBalancer --> Backend1
    LoadBalancer --> Backend2
    LoadBalancer --> BackendN

    Backend1 --> Gemini
    Backend2 --> Gemini
    BackendN --> Gemini

    Gemini --> AgentRuntime

    Backend1 --> YouTube
    Backend1 --> Spotify
    Backend2 --> YouTube
    Backend2 --> Spotify

    Backend1 --> CloudLogging
    Backend2 --> CloudLogging
    BackendN --> CloudLogging
    CloudLogging --> CloudMonitoring
```

---

## Component Details

### Frontend Components

#### 1. App.jsx (Main Application)

**Responsibility**: Central integration hub for all components and global state management.

**State Management**:
```javascript
{
  isLoading: boolean,                      // Loading indicator
  orchestrationResponse: object | null,    // Current AI response
  activities: array,                       // History of orchestrations
  apiStatus: { available, error },         // Backend health
  presets: array,                          // Loaded presets
  selectedPreset: object | null,           // Current preset
  currentPatientState: object | null       // Last submitted state
}
```

**Key Functions**:
- `handleOrchestrate(state)` - Main orchestration handler
- `handlePresetSelect(preset)` - Preset selection handler
- `handleClearLog()` - Clear activity history
- `handleExportLog()` - Export to JSON

**Integration Points**:
- All 7 React components
- API service layer
- Error boundary wrapper

#### 2. StateController.jsx

**Responsibility**: Patient state input with real-time validation.

**Props**:
```javascript
{
  onStateChange: (state) => void,
  disabled: boolean,
  initialState: object
}
```

**Key Features**:
- Segmented button controls (age, HR, movement, context)
- Real-time HR-movement correlation validation
- Visual error feedback
- Status indicator (valid/invalid)

**Validation Logic**:
```javascript
const validateCorrelation = (hr, mv) => {
  const hrBin = getHeartRateBin(hr);
  const mvBin = getMovementBin(mv);
  return Math.abs(hrBin - mvBin) <= 1;
};
```

#### 3. LampVisualizer.jsx

**Responsibility**: Animated 3D lamp visualization with therapeutic lighting effects.

**Props**:
```javascript
{
  color: string,              // Hex color
  lux: number,                // 0-1000
  reasoning: string,          // AI explanation
  transitionSeconds: number   // Default: 2
}
```

**Visual Effects**:
- 3D radial gradient (darken/lighten colors)
- Dynamic glow (box-shadow based on lux)
- Pulse animation for high brightness
- Smooth 2-second transitions

**Color Utilities Used**:
- `darkenColor()` - Creates depth
- `lightenColor()` - Creates highlights
- `getLuminance()` - Calculates brightness

#### 4. MusicPlayer.jsx

**Responsibility**: Music playback with YouTube embed and playlist management.

**Props**:
```javascript
{
  tracks: array,              // Playlist
  volume: number,             // 0-100
  reasoning: string,          // AI analysis
  primaryTrack: object        // Main track
}
```

**Features**:
- YouTube iframe embed
- Playlist navigation
- Volume indicator (color-coded)
- Track metadata display
- Therapeutic tags

#### 5. PresetButtons.jsx

**Responsibility**: Quick scenario selection for common patient states.

**Props**:
```javascript
{
  onPresetSelect: (preset) => void,
  disabled: boolean,
  selectedPreset: object
}
```

**Built-in Presets**:
1. 👶 Sleeping Infant (0-1, HR 40-50, M1)
2. 🧒 Resting Toddler (1-3, HR 50-70, M2)
3. ⚽ Active Child (7-10, HR 90-110, M4)
4. 😰 Anxious Teen (10-15, HR 70-90, M2, anxiety)
5. 🏥 Post-Surgery (3-7, HR 50-70, M1, post_surgery)

#### 6. ActivityLog.jsx

**Responsibility**: Activity history with filtering and export.

**Props**:
```javascript
{
  activities: array,
  onClear: () => void,
  onExport: () => void
}
```

**Features**:
- Filter options (all/valid/invalid)
- Timestamps
- Patient state badges
- Orchestration summary
- Export to JSON
- Clear with confirmation

#### 7. ErrorBoundary.jsx

**Responsibility**: Catch React rendering errors and display graceful fallback UI.

**Methods**:
- `static getDerivedStateFromError(error)` - Update state on error
- `componentDidCatch(error, errorInfo)` - Log error details
- `handleReset()` - Reset error state

### Backend Components

#### 1. FastAPI Application (main.py)

**Responsibility**: HTTP server and routing.

**Middleware**:
- CORS middleware (allow frontend origin)
- Request logging middleware
- Error handling middleware

**Routes**:
- `GET /health` - Health check
- `GET /status` - System status
- `POST /validate` - State validation
- `POST /orchestrate` - Main orchestration
- `GET /presets` - Preset scenarios
- `GET /docs` - Swagger documentation

#### 2. State Manager (services/state_manager.py)

**Responsibility**: Patient state validation and sleep detection.

**Key Functions**:
```python
def validate_state(patient_state: PatientState) -> dict:
    """Validates HR-movement correlation."""
    hr_bin = get_heart_rate_bin(patient_state.heart_rate)
    movement_bin = get_movement_bin(patient_state.movement)

    if abs(hr_bin - movement_bin) > 1:
        return {"is_valid": False, "message": "..."}
    return {"is_valid": True}

def detect_sleep(hr: str, movement: str, duration_minutes: int) -> dict:
    """Detects if patient is sleeping."""
    if hr == "40-50" and movement == "M1" and duration_minutes >= 10:
        return {"is_sleeping": True}
    return {"is_sleeping": False}
```

#### 3. Vertex AI Service (services/vertex_ai_service.py)

**Responsibility**: Wrapper for Vertex AI API calls.

**Methods**:
```python
def initialize_agents() -> None:
    """Initialize all AI agents."""

def generate_content(prompt: str, model: str) -> str:
    """Generate text content from Gemini."""

def generate_structured_content(prompt: str, schema: dict) -> dict:
    """Generate structured JSON response."""
```

#### 4. Multi-Agent System (agents/)

**Maestro Agent** (`agents/maestro.py`):
- Orchestrates Safety, Environment, and Music agents
- Compiles responses into unified output
- Generates summary

**Safety Monitor Agent** (`agents/safety_monitor.py`):
- Validates patient state
- Checks physiological plausibility
- Returns safety assessment

**Environment Agent** (`agents/environment_agent.py`):
- Decides light color based on age, context, energy
- Calculates lux based on activity level
- Applies color psychology principles

**Music Therapist Agent** (`agents/music_therapist.py`):
- Filters music by age group
- Matches energy level to patient state
- Applies medical context (anxiety, post-surgery, etc.)
- Determines volume recommendation

---

## Multi-Agent System

### Agent Hierarchy

```
Maestro Agent (Orchestrator)
├── Safety Monitor Agent (Validation)
├── Environment Agent (Lighting)
└── Music Therapist Agent (Music)
```

### Agent Communication Protocol

**1. Maestro Initiates**:
```python
async def orchestrate(patient_state: PatientState) -> OrchestrationResponse:
    # Parallel agent execution
    safety_result = await safety_agent.validate(patient_state)
    light_result = await environment_agent.decide(patient_state)
    music_result = await music_agent.select(patient_state)

    # Compile results
    return compile_response(safety_result, light_result, music_result)
```

**2. Agents Execute Independently**:
- Each agent makes its own Gemini API call
- No inter-agent communication
- Results returned to Maestro

**3. Maestro Compiles**:
- Combines all agent responses
- Generates overall summary
- Returns unified orchestration response

### Agent System Prompts

Each agent has a specialized system prompt with:
- Role definition
- Medical/therapeutic knowledge
- Input/output format
- Examples (few-shot learning)

**Example (Environment Agent)**:
```python
SYSTEM_PROMPT = """
You are an Environment Agent specializing in therapeutic lighting for pediatric patients.

Your expertise:
- Color psychology (warm=calming, cool=energizing, blue=anxiety-reducing)
- Pediatric age-appropriate lighting
- Medical context considerations (anxiety, post-surgery, pain)
- Circadian rhythm principles

For each patient state, determine:
1. Light color (hex code) based on therapeutic needs
2. Illuminance (lux) based on activity level
3. Reasoning for your choices

Examples:
...
"""
```

---

## Data Flow

### 1. User Input → Validation

```
User selects state
  ↓
StateController validates HR-movement correlation
  ↓
If invalid → Show error banner
If valid → Enable orchestration
```

### 2. Orchestration Request

```
User clicks "Orchestrate" or selects Preset
  ↓
Frontend: handleOrchestrate(state)
  ↓
App.jsx: setIsLoading(true)
  ↓
API Client: POST /orchestrate with correlation ID
  ↓
Request Interceptor: Add headers, log request
  ↓
Fetch with Retry Logic (up to 2 retries)
```

### 3. Backend Processing

```
FastAPI receives request
  ↓
Validate request schema (Pydantic)
  ↓
State Manager: validate_state()
  ↓
Maestro Agent: orchestrate()
  ↓
[Parallel] Safety + Environment + Music agents
  ↓
Each agent calls Gemini 2.5 API
  ↓
Maestro compiles responses
  ↓
Generate summary
  ↓
Return JSON response
```

### 4. Response Handling

```
Backend returns 200 OK with JSON
  ↓
Response Interceptor: Log response, check errors
  ↓
API Client returns data to App.jsx
  ↓
App.jsx: setOrchestrationResponse(data)
  ↓
App.jsx: Add to activities array
  ↓
App.jsx: setIsLoading(false)
  ↓
React re-renders components with new data
  ↓
LampVisualizer updates color/lux (2s transition)
MusicPlayer loads YouTube video
ActivityLog shows new entry
```

### 5. Error Flow

```
Error occurs (network, validation, AI failure)
  ↓
Retry Logic attempts (up to 2 times)
  ↓
If still failing → Throw APIError
  ↓
Caught in App.jsx
  ↓
Add error to activities array with is_valid=false
  ↓
API status indicator turns red
  ↓
Error banner shown
  ↓
ActivityLog displays error message
```

---

## Technology Stack

### Frontend

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 18.2.0 | UI library |
| **Tailwind CSS** | 3.4.0 | Styling framework |
| **PropTypes** | 15.8.1 | Type checking |
| **Create React App** | 5.0.1 | Build tooling |
| **Fetch API** | Native | HTTP client |

**Build Output**:
- Optimized bundle
- Code splitting
- Tree shaking
- Minification

### Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.11+ | Runtime |
| **FastAPI** | 0.104.1 | Web framework |
| **Uvicorn** | 0.24.0 | ASGI server |
| **Pydantic** | 2.5.2 | Data validation |
| **Google Cloud AI Platform** | 1.38.1 | Vertex AI SDK |
| **python-dotenv** | 1.0.0 | Environment management |

**Runtime Features**:
- Async/await support
- Type hints
- Automatic API docs (Swagger/ReDoc)

### AI Platform

| Service | Model | Purpose |
|---------|-------|---------|
| **Vertex AI** | Gemini 2.5 Flash | Fast agent responses |
| **Vertex AI** | Gemini 2.5 Pro | High-quality reasoning |

**Agent Configuration**:
- Temperature: 0.7 (balanced creativity)
- Max tokens: 1024 (sufficient for responses)
- Top-p: 0.95 (diverse outputs)

### External APIs

| API | Purpose | Rate Limit |
|-----|---------|-----------|
| **YouTube Data API v3** | Video IDs, metadata | 10,000 units/day |
| **Spotify Web API** | Track search, metadata | 1,000 requests/hour |

### Deployment

| Service | Purpose | Scaling |
|---------|---------|---------|
| **Cloud Run** | Backend hosting | 0-10 instances |
| **Firebase Hosting** | Frontend hosting | Global CDN |
| **Cloud Build** | CI/CD | On-demand |
| **Secret Manager** | API keys | N/A |
| **Cloud Logging** | Centralized logs | N/A |

---

## Deployment Architecture

### Development Environment

```
Local Machine
├── Backend: localhost:8000 (Uvicorn)
├── Frontend: localhost:3000 (React Dev Server)
└── Vertex AI: us-central1 (GCP)
```

### Production Environment

```
Google Cloud Platform
├── Frontend: Firebase Hosting (Global CDN)
├── Backend: Cloud Run (us-central1)
├── AI: Vertex AI (us-central1)
├── Logging: Cloud Logging
└── Monitoring: Cloud Monitoring
```

### Scaling Strategy

**Backend (Cloud Run)**:
- Min instances: 1 (always warm)
- Max instances: 10
- Autoscaling based on:
  - CPU utilization (>70%)
  - Request count (>100 concurrent)
  - Request latency (>5s)

**Frontend (Firebase)**:
- Global CDN distribution
- Automatic caching
- HTTP/2 support

**AI (Vertex AI)**:
- Managed by Google
- Automatic scaling
- Regional deployment

---

## Security & Privacy

### Data Protection

**Patient Data**:
- No PII stored (age group, not exact age)
- No personally identifiable information
- Activity logs stored client-side only
- HIPAA compliance considerations (future)

**API Security**:
- CORS restricted to known origins
- Rate limiting (future enhancement)
- API key authentication (future enhancement)

**Secrets Management**:
- Environment variables for configuration
- GCP Secret Manager for API keys (production)
- Service account keys never committed to git

### Network Security

**HTTPS Everywhere**:
- Firebase Hosting: HTTPS by default
- Cloud Run: HTTPS endpoints
- All external API calls over HTTPS

**CORS Configuration**:
```python
origins = [
    "http://localhost:3000",  # Development
    "https://beatsuite.web.app"  # Production
]
```

---

## Scalability

### Current Capacity

- **Concurrent Users**: 100+
- **Requests/Second**: 10+
- **AI Processing**: 2-10 seconds per request
- **Database**: None (stateless)

### Bottlenecks

1. **Vertex AI API Calls**: Rate limited by GCP quotas
2. **Music API Calls**: Rate limited by Spotify/YouTube
3. **Cold Start**: Cloud Run instances (~2 seconds)

### Optimization Strategies

**Caching**:
- Music database cached in memory
- Preset responses cached (future)
- API responses cached client-side

**Connection Pooling**:
- Reuse HTTP connections
- Keep-alive for external APIs

**Async Processing**:
- Parallel agent execution
- Non-blocking I/O

---

## Future Enhancements

### Phase 2: Real-time Monitoring

- WebSocket support for live updates
- Multi-room dashboard
- Real-time heart rate monitoring integration
- Nurse/clinician interface

### Phase 3: Data Analytics

- Historical data storage (Firestore)
- Pattern analysis
- Outcome tracking
- Therapeutic effectiveness metrics

### Phase 4: Advanced Features

- Voice control integration
- Custom playlist creation
- Sleep cycle tracking
- Wake-up light therapy
- Circadian rhythm optimization

### Phase 5: Enterprise Features

- HIPAA compliance
- EHR integration
- Role-based access control
- Audit logging
- Multi-tenancy

---

## Appendix

### Key File Locations

**Backend**:
- Main application: `backend/main.py`
- Configuration: `backend/config.py`
- Agents: `backend/agents/`
- Services: `backend/services/`
- Models: `backend/models/`
- Tests: `backend/tests/`

**Frontend**:
- Main application: `frontend/src/App.jsx`
- Components: `frontend/src/components/`
- API client: `frontend/src/services/api.js`
- Utilities: `frontend/src/utils/`

**Documentation**:
- API reference: `docs/API.md`
- Setup guide: `docs/SETUP.md`
- Architecture: `docs/ARCHITECTURE.md` (this file)
- Troubleshooting: `docs/TROUBLESHOOTING.md`

### Related Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [React Documentation](https://react.dev)
- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [Gemini API Reference](https://ai.google.dev/docs)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)

---

*Last Updated: 2025-11-19*
*Architecture Version: 1.0.0*
*Status: Production-ready*
