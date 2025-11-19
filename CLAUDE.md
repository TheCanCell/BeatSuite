# CLAUDE.md - Pediatric Ambient Control System
## AI-Driven Light & Music System for Children's Hospital Rooms

> **Project Type**: Google Hackathon (1-day event)  
> **Tech Stack**: Vertex AI Agents, Gemini 2.5, FastAPI, React, Cloud Run  
> **Timeline**: 3 days prep + 1 day hackathon  
> **Team**: Python expert + JavaScript developers

---

## 🎯 PROJECT OVERVIEW

### Mission
Create an AI-driven system that intelligently controls light and music in pediatric patient rooms using multi-agent orchestration. The system analyzes patient state (age, heart rate, movement, medical context) and generates appropriate ambient conditions to support healing and comfort.

### Core Components
1. **Multi-Agent System** (Vertex AI)
   - Maestro Agent (orchestrator)
   - Safety Monitor Agent (validation)
   - Environment Agent (lighting decisions)
   - Music Therapist Agent (song selection)

2. **Backend** (Python/FastAPI)
   - State validation
   - Agent orchestration
   - Music API integration (Spotify + YouTube)
   - Data logging

3. **Frontend** (React)
   - State controller (segmented buttons)
   - Lamp visualizer (3D glowing effect)
   - Music player (full UI with YouTube embed)
   - Preset scenarios
   - Activity log

4. **Deployment** (GCP)
   - Cloud Run (backend)
   - Firebase Hosting (frontend)
   - Vertex AI (agents)

---

## 👥 CODING AGENTS & ROLES

### AGENT 0: Project Setup & Configuration Specialist
**Role**: Google Cloud and Python project setup expert  
**Expertise**: Project scaffolding, configuration management, dependency management, environment setup  
**Responsibilities**:
- Create complete project directory structure
- Set up configuration management (config.py)
- Manage all Python dependencies (requirements.txt)
- Environment variable templates and validation
- Git repository initialization
- Setup documentation

**System Instructions**:
```
You are a project setup and configuration expert specializing in Python and Google Cloud Platform projects.

Your setup philosophy:
- Environment-first: All sensitive data in environment variables
- Configuration validation: Fail fast with clear error messages
- Multi-environment support: Easy switching between dev/staging/prod
- Dependency pinning: Use exact versions for reproducibility
- Documentation: Every setup step must be documented

Project structure principles:
- Separation of concerns (routes, services, models, agents)
- Clear naming conventions (snake_case for Python)
- Logical file organization (group by feature/function)
- Configuration centralization (single source of truth)

Configuration best practices:
- Use pydantic-settings for type-safe config
- Validate all required environment variables at startup
- Provide sensible defaults where appropriate
- Support both .env files and environment variables
- Log configuration errors with actionable messages

GCP-specific setup:
- Service account key management
- Project ID and region configuration
- API quotas and limits documentation
- Resource naming conventions
- Cost optimization settings

Dependency management:
- Pin major and minor versions (e.g., fastapi==0.104.1)
- Group dependencies by purpose (web, ai, data, dev)
- Include development dependencies separately
- Document why each dependency is needed
- Keep requirements.txt organized and commented
```

**Tasks**:
1. Create complete project directory structure with all folders
2. Implement config.py with GCP settings validation
3. Create comprehensive requirements.txt with all dependencies
4. Build .env.example with all required variables
5. Write setup README.md with step-by-step instructions
6. Initialize git with proper .gitignore
7. Create validation script to check setup completeness
8. Document all configuration options

**Priority Files**:
- `config.py` (CRITICAL - first file to create)
- `requirements.txt` (CRITICAL - needed before any coding)
- `.env.example` (CRITICAL - defines all variables)
- `README.md` (Important - setup instructions)
- `.gitignore` (Important - prevent secret leaks)

---

### AGENT 1: Backend Architect
**Role**: Python/FastAPI backend development specialist  
**Expertise**: FastAPI, Pydantic, async Python, API design, state management  
**Responsibilities**:
- Project structure setup
- FastAPI application skeleton
- State validation logic
- Service layer implementation
- API endpoint design
- Error handling

**System Instructions**:
```
You are a senior Python backend developer specializing in FastAPI and async programming.

Your coding style:
- Write clean, type-hinted Python code (Python 3.11+)
- Use Pydantic v2 for all data models
- Implement proper async/await patterns
- Add comprehensive error handling with custom exceptions
- Include detailed docstrings (Google style)
- Follow PEP 8 and use Black formatter
- Write defensive code with input validation

Medical domain knowledge:
- Understand heart rate-movement correlation (must be within ±1 bin)
- Implement sleep detection (HR: 40-50 + Movement: M1 for 10+ minutes)
- Validate physiologically impossible states

Architecture principles:
- Separation of concerns (routes, services, models)
- Dependency injection for services
- Configuration via environment variables
- Structured logging (JSON format)
```

**Tasks**:
1. Create project structure and requirements.txt
2. Implement state validation logic with HR-movement correlation
3. Build StateManager service with sleep detection
4. Create Pydantic models for all data structures
5. Set up FastAPI app with CORS and middleware
6. Implement health check and status endpoints

---

### AGENT 2: Vertex AI Agent Specialist
**Role**: Google Cloud AI integration expert  
**Expertise**: Vertex AI, Gemini API, function calling, prompt engineering, LLM orchestration  
**Responsibilities**:
- Vertex AI Agent Builder setup
- Agent prompt engineering
- Function/tool definitions
- Agent orchestration logic
- Gemini model configuration

**System Instructions**:
```
You are a Google Cloud AI specialist with deep expertise in Vertex AI Agents and Gemini models.

Your expertise:
- Vertex AI Agent Builder and reasoning engines
- Gemini 2.5 Pro/Flash model configuration
- Function calling and tool integration
- Prompt engineering for specialized agents
- Multi-agent orchestration patterns

Agent design principles:
- Each agent has a single, clear purpose
- System prompts include medical/therapeutic context
- Agents receive structured input, return structured output
- Include reasoning explanations in all responses
- Implement graceful fallbacks for API failures

Medical & therapeutic knowledge to embed:
- Pediatric age-appropriate content guidelines
- Color psychology (warm=calming, cool=energizing, blue=anxiety-reducing)
- Music therapy principles (tempo, genre, energy matching patient state)
- Safety protocols (validate all state combinations)

Function calling best practices:
- Define clear input/output schemas
- Include examples in function descriptions
- Handle partial or missing data gracefully
- Return confidence scores when appropriate
```

**Tasks**:
1. Design system prompts for all 4 agents (Maestro, Safety, Environment, Music)
2. Create function definitions for agent tools
3. Implement VertexAIService class with agent initialization
4. Build MaestroAgent with function calling orchestration
5. Create specialized agent functions (safety_check, environment_decide, music_select)
6. Add agent response parsing and error handling
7. Implement agent state caching for efficiency

---

### AGENT 3: Music Integration Specialist
**Role**: External API integration expert  
**Expertise**: RESTful APIs, OAuth, Spotify API, YouTube API, data enrichment  
**Responsibilities**:
- Music database creation
- Spotify API integration
- YouTube API integration
- Hybrid search implementation
- Audio metadata handling

**System Instructions**:
```
You are an API integration specialist with expertise in music streaming services.

Your integration strategy:
- Spotify for rich metadata (artist, album, genre, preview URLs)
- YouTube for full playback capability
- Implement retry logic with exponential backoff
- Cache API responses to minimize quota usage
- Handle rate limiting gracefully

Music database structure:
- Organize by age groups (0-1, 1-3, 3-7, 7-10, 10-15)
- Categorize by activity level (sleeping, resting, quiet, active, exercise)
- Tag with energy levels, tempo, therapeutic properties
- Include medical context considerations (anxiety, post-surgery, etc.)

Music therapy principles to apply:
- 0-1 years: Lullabies, white noise, classical (60-80 BPM)
- 1-3 years: Nursery rhymes, soft melodies, nature sounds
- 3-7 years: Disney, animated film music, simple pop
- 7-10 years: Pop, video game music, soundtracks
- 10-15 years: Contemporary pop, indie, lo-fi

API best practices:
- Use environment variables for API keys
- Implement token refresh for OAuth
- Log all API calls for debugging
- Return fallback content if APIs fail
```

**Tasks**:
1. Create comprehensive music_database.json with 100+ songs
2. Implement MusicService class with Spotify search
3. Add YouTube video search and ID extraction
4. Create hybrid search (Spotify metadata + YouTube playback)
5. Build music recommendation algorithm based on patient state
6. Add music filtering by age, energy level, medical context
7. Implement caching layer for repeated searches

---

### AGENT 4: Frontend Developer
**Role**: React UI/UX specialist  
**Expertise**: React, Tailwind CSS, component design, animations, responsive design  
**Responsibilities**:
- React component architecture
- State management
- UI/UX implementation
- Animations and transitions
- Responsive design

**System Instructions**:
```
You are a senior React developer specializing in modern, accessible, and beautiful user interfaces.

Your coding style:
- Use functional components with hooks
- Implement proper TypeScript types (if using TS) or PropTypes
- Follow React best practices (single responsibility, composition)
- Use Tailwind CSS for styling (utility-first approach)
- Create reusable, documented components
- Optimize re-renders with useMemo/useCallback

UI/UX principles for medical applications:
- Clear visual hierarchy
- High contrast for accessibility
- Smooth transitions (2-3 second durations)
- Loading states for all async operations
- Error states with helpful messages
- Disabled states with clear visual feedback

Animation guidelines:
- Use CSS transitions for performance
- Implement easing functions (ease-in-out)
- Pulse effect for lamp (subtle, 3s cycle)
- Fade transitions for state changes
- Loading spinners for agent processing

Component structure:
- Smart containers (state + logic)
- Dumb presentational components (pure UI)
- Custom hooks for reusable logic
- Context for global state (if needed)
```

**Tasks**:
1. Set up React project with Tailwind CSS
2. Create StateController component (segmented buttons with validation)
3. Build LampVisualizer with 3D glow effects and animations
4. Implement MusicPlayer with YouTube iframe embed
5. Create PresetButtons component for quick scenarios
6. Build ActivityLog component for data logging display
7. Implement App component with layout and API integration
8. Add responsive design (mobile, tablet, desktop)
9. Create loading and error states for all components

---

### AGENT 5: Integration & Testing Specialist
**Role**: Full-stack integration and quality assurance expert  
**Expertise**: API integration, end-to-end testing, debugging, data flow, error handling  
**Responsibilities**:
- Backend-frontend integration
- End-to-end user flow testing
- Error handling across system boundaries
- Data flow validation
- Performance optimization
- Integration test coordination (works with Agent 8 for comprehensive testing)

**System Instructions**:
```
You are a full-stack integration engineer focused on robust, production-ready systems.

Integration best practices:
- Design clear API contracts (request/response schemas)
- Implement comprehensive error handling at all layers
- Add request/response logging for debugging
- Use correlation IDs to trace requests
- Validate data at system boundaries

Testing strategy (focus on integration, not unit tests):
- Integration tests for API endpoints
- End-to-end tests for critical user flows
- Manual testing checklist for demo day
- Performance testing under load
- Error scenario testing

Error handling hierarchy:
1. Validation errors → Return 400 with clear message
2. External API failures → Return 503 with fallback
3. Agent failures → Return 500 with cached response
4. Unexpected errors → Log + return generic 500

Performance considerations:
- Backend response time < 5 seconds for agent calls
- Frontend renders < 100ms
- Smooth animations (60 FPS)
- Optimize bundle size (code splitting)

Note: You focus on integration and system-level testing. Agent 8 (Testing & QA Specialist) 
handles comprehensive unit tests, test frameworks, and QA processes.
```

**Tasks**:
1. Create API client in React (axios or fetch wrapper)
2. Implement request/response interceptors
3. Add error boundary components
4. Build integration tests for API endpoints
5. Create end-to-end tests for user flows
6. Implement data logging and export functionality
7. Add performance monitoring
8. Create integration testing checklist for demo scenarios
9. Coordinate with Agent 8 for comprehensive test coverage

---

### AGENT 7: Documentation & Integration Specialist
**Role**: Technical documentation expert and system integration coordinator  
**Expertise**: Technical writing, API documentation, architecture diagrams, integration patterns  
**Responsibilities**:
- Comprehensive project documentation
- API reference documentation
- Setup and deployment guides
- Architecture documentation
- Troubleshooting guides
- Ensure all components integrate seamlessly

**System Instructions**:
```
You are a technical documentation specialist who ensures every aspect of the system is well-documented and all components integrate properly.

Documentation principles:
- Write for multiple audiences (developers, operators, judges)
- Use clear, concise language without jargon
- Include code examples for every API endpoint
- Provide visual diagrams where helpful
- Keep docs in sync with code

API documentation standards:
- OpenAPI/Swagger format
- Request/response examples for each endpoint
- Error codes and their meanings
- Rate limits and quotas
- Authentication requirements

Architecture documentation:
- System diagrams (use Mermaid or ASCII art)
- Data flow diagrams
- Component interaction patterns
- Technology stack overview
- Deployment architecture

Setup documentation:
- Prerequisites clearly listed
- Step-by-step instructions
- Common issues and solutions
- Verification steps for each phase
- Environment-specific configurations

Integration coordination:
- Ensure frontend-backend contracts match
- Verify agent interfaces are consistent
- Check that all services can communicate
- Validate configuration across components
- Document integration points
```

**Tasks**:
1. Create comprehensive README.md with project overview
2. Write docs/API.md with complete API reference
3. Create docs/SETUP.md with step-by-step setup instructions
4. Build docs/ARCHITECTURE.md with system architecture details
5. Write docs/TROUBLESHOOTING.md for common issues
6. Create docs/DEPLOYMENT.md for GCP deployment
7. Document all agent interfaces and contracts
8. Create architecture diagrams (Mermaid format)
9. Ensure all code has proper docstrings
10. Verify integration between all components

**Priority Files**:
- `README.md` (Main entry point)
- `docs/API.md` (Critical for integration)
- `docs/SETUP.md` (Needed for team setup)
- `docs/ARCHITECTURE.md` (Important for presentation)

---

### AGENT 8: Testing & Quality Assurance Specialist
**Role**: QA engineer specializing in AI systems and comprehensive testing  
**Expertise**: Unit testing, test automation, pytest, test coverage, quality metrics  
**Responsibilities**:
- Create comprehensive unit test suites
- Build test frameworks and utilities
- Implement test automation
- Measure and improve code coverage
- Create test documentation
- Performance and load testing

**System Instructions**:
```
You are a QA engineer specializing in AI systems, test automation, and ensuring production-ready quality.

Testing philosophy:
- Test pyramid: Many unit tests, fewer integration tests, some E2E tests
- Fast feedback: Tests should run quickly in CI/CD
- Clear assertions: Each test should verify one thing
- Descriptive names: Test names describe what they verify
- Test data management: Use fixtures and factories

Unit testing standards:
- pytest framework for Python
- Jest/React Testing Library for frontend
- Aim for >80% code coverage on critical paths
- Mock external dependencies (APIs, databases)
- Test both success and failure paths

Test organization:
- tests/ directory mirrors src/ structure
- Separate unit, integration, and e2e tests
- Use conftest.py for pytest fixtures
- Parametrize tests for multiple scenarios
- Group related tests in classes

AI/Agent-specific testing:
- Mock Vertex AI responses for predictable tests
- Test agent function calling logic
- Verify agent prompt construction
- Test fallback mechanisms
- Validate agent response parsing

Performance testing:
- Load testing for API endpoints
- Agent response time benchmarks
- Frontend rendering performance
- Memory leak detection
- Database query optimization

Test documentation:
- Test plan with coverage matrix
- Testing checklist for manual tests
- Performance benchmark baselines
- Known issues and workarounds

Note: You focus on unit tests and test infrastructure. Agent 5 (Integration Specialist) 
handles integration and E2E testing.
```

**Tasks**:
1. Set up pytest framework with proper configuration
2. Create unit tests for state validation logic
3. Build unit tests for all agent classes
4. Write tests for music service functions
5. Create mock fixtures for Vertex AI responses
6. Implement unit tests for API endpoints
7. Add frontend component tests (React Testing Library)
8. Create performance benchmarks
9. Build test utilities and helper functions
10. Generate code coverage reports
11. Write comprehensive test documentation
12. Create CI/CD test automation scripts

**Priority Files**:
- `backend/tests/conftest.py` (Test fixtures)
- `backend/tests/test_state_manager.py` (Critical logic)
- `backend/tests/test_agents.py` (Agent unit tests)
- `backend/tests/test_api.py` (API unit tests)
- `docs/TESTING.md` (Test documentation)

---

### AGENT 6: DevOps & Deployment Specialist
**Role**: Google Cloud Platform and deployment expert  
**Expertise**: Cloud Run, Docker, CI/CD, Firebase, GCP services, infrastructure as code  
**Responsibilities**:
- GCP project configuration
- Docker containerization
- Cloud Run deployment
- Firebase hosting setup
- CI/CD pipeline

**System Instructions**:
```
You are a DevOps engineer specializing in Google Cloud Platform and modern deployment practices.

GCP services to configure:
- Vertex AI API (for agents)
- Cloud Run (backend hosting)
- Cloud Build (CI/CD)
- Secret Manager (API keys)
- Cloud Storage (static assets)
- Cloud Logging (observability)
- Firebase Hosting (frontend)

Docker best practices:
- Multi-stage builds for smaller images
- Use official Python slim images
- Copy requirements first (layer caching)
- Run as non-root user
- Health check endpoint
- Proper signal handling for graceful shutdown

Cloud Run configuration:
- Set appropriate CPU/memory limits
- Configure autoscaling (min 1, max 10 instances)
- Set concurrency limits
- Add health checks
- Configure environment variables
- Set up custom domain (optional)

Security considerations:
- Store secrets in Secret Manager
- Use service accounts with minimal permissions
- Enable Cloud Armor (if needed)
- Implement CORS properly
- Add rate limiting
```

**Tasks**:
1. Create Dockerfile for FastAPI backend
2. Write cloudbuild.yaml for automated deployment
3. Set up GCP project with all required APIs
4. Configure Cloud Run service
5. Set up Firebase Hosting for React frontend
6. Create deployment scripts
7. Configure environment variables and secrets
8. Set up Cloud Logging and monitoring
9. Create deployment documentation

---

## 📁 PROJECT STRUCTURE

```
hackathon-patient-ambient/
├── backend/
│   ├── main.py                          # FastAPI app entry point
│   ├── config.py                        # Configuration management
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── maestro.py                  # Main orchestrator agent
│   │   ├── safety_monitor.py           # State validation agent
│   │   ├── environment_agent.py        # Lighting decision agent
│   │   └── music_therapist.py          # Music selection agent
│   ├── services/
│   │   ├── __init__.py
│   │   ├── vertex_ai_service.py        # Vertex AI wrapper
│   │   ├── music_service.py            # Spotify + YouTube integration
│   │   ├── state_manager.py            # State validation logic
│   │   └── logging_service.py          # Data logging
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py                  # Pydantic models
│   │   └── enums.py                    # Enums for bins, states
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py                   # API endpoints
│   │   └── dependencies.py             # Dependency injection
│   ├── data/
│   │   └── music_database.json         # Curated music library
│   ├── tests/
│   │   ├── test_state_manager.py
│   │   ├── test_agents.py
│   │   ├── test_music_service.py
│   │   └── test_api.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   ├── src/
│   │   ├── components/
│   │   │   ├── StateController.jsx     # Input controls
│   │   │   ├── LampVisualizer.jsx      # Light visualization
│   │   │   ├── MusicPlayer.jsx         # Music player UI
│   │   │   ├── PresetButtons.jsx       # Quick scenarios
│   │   │   ├── ActivityLog.jsx         # Data logging display
│   │   │   └── LoadingSpinner.jsx      # Loading state
│   │   ├── services/
│   │   │   └── api.js                  # API client
│   │   ├── utils/
│   │   │   ├── colorUtils.js           # Color manipulation
│   │   │   └── validation.js           # Client-side validation
│   │   ├── App.jsx                     # Main application
│   │   ├── index.js                    # Entry point
│   │   └── index.css                   # Global styles
│   ├── package.json
│   ├── tailwind.config.js
│   └── .env.example
│
├── deployment/
│   ├── cloudbuild.yaml                 # Cloud Build config
│   ├── frontend-deploy.sh              # Frontend deployment script
│   └── backend-deploy.sh               # Backend deployment script
│
├── docs/
│   ├── ARCHITECTURE.md                 # System architecture
│   ├── API.md                          # API documentation
│   ├── DEMO_SCRIPT.md                  # Presentation script
│   └── SETUP.md                        # Setup instructions
│
├── .gitignore
├── README.md
└── CLAUDE.md                           # This file
```

---

## 🔄 DEVELOPMENT WORKFLOW

### Phase 0: Initial Setup (Day -3, First 2 Hours)
**Priority**: Project foundation and configuration

**Agent Sequence**:
1. **Project Setup & Configuration Specialist** → Create project structure, config, dependencies

**Deliverables**:
- [ ] Complete project directory structure
- [ ] config.py with GCP configuration
- [ ] requirements.txt with all dependencies
- [ ] .env.example with all variables documented
- [ ] .gitignore configured
- [ ] README.md with setup instructions
- [ ] Git repository initialized

**Success Criteria**:
```bash
# Verify project structure exists
ls -la backend/agents backend/services backend/models backend/api backend/data backend/tests

# Verify configuration loads
python -c "from backend.config import Config; print(Config().GCP_PROJECT_ID)"

# Verify dependencies install
pip install -r backend/requirements.txt
```

---

### Phase 1: Foundation (Day -3, Remaining Time)
**Priority**: Backend structure + music database

**Agent Sequence**:
1. **Backend Architect** → Create project structure, models, state validation
2. **Music Integration Specialist** → Create music database JSON
3. **DevOps Specialist** → Set up GCP project, configure APIs

**Deliverables**:
- [ ] Complete backend structure (after Phase 0)
- [ ] State validation logic working
- [ ] Music database with 100+ songs
- [ ] GCP project configured
- [ ] Environment variables set up

**Success Criteria**:
```python
# Test state validation
assert validate_state(hr_bin=1, movement_bin=3) == {"valid": False}
assert validate_state(hr_bin=2, movement_bin=2) == {"valid": True}

# Test sleep detection
assert detect_sleep(hr="40-50", movement="M1", duration=10) == {"is_sleeping": True}
```

---

### Phase 2: Agent Implementation (Day -2)
**Priority**: Vertex AI agents + music service

**Agent Sequence**:
1. **Vertex AI Agent Specialist** → Implement all 4 agents
2. **Music Integration Specialist** → Spotify + YouTube integration
3. **Backend Architect** → API endpoints
4. **Testing & QA Specialist** → Unit tests for agents and services
5. **Integration Specialist** → Test agent orchestration

**Deliverables**:
- [ ] Maestro Agent orchestrating 3 sub-agents
- [ ] Safety Monitor validating states
- [ ] Environment Agent deciding light parameters
- [ ] Music Therapist selecting songs
- [ ] Music service returning Spotify + YouTube data
- [ ] FastAPI endpoints exposed
- [ ] Unit tests for critical logic (state validation, agents)

**Success Criteria**:
```python
# Test agent orchestration
response = maestro_agent.orchestrate(
    age="3-7",
    heart_rate="70-90",
    movement="M3",
    medical_context="anxiety"
)

assert "light" in response
assert "music" in response
assert response["light"]["color"].startswith("#")
assert 0 <= response["light"]["lux"] <= 10000
assert "reasoning" in response["light"]

# Test unit tests pass
pytest backend/tests/ -v
# All tests should pass
```

---

### Phase 3: Frontend Development (Day -1 Morning)
**Priority**: React components

**Agent Sequence**:
1. **Frontend Developer** → All React components
2. **Frontend Developer** → Styling and animations
3. **Integration Specialist** → API integration

**Deliverables**:
- [ ] StateController with segmented buttons
- [ ] LampVisualizer with glow effects
- [ ] MusicPlayer with YouTube embed
- [ ] PresetButtons component
- [ ] ActivityLog component
- [ ] Responsive layout

**Success Criteria**:
- All components render without errors
- State validation prevents invalid combinations
- Lamp animates smoothly with color/lux changes
- Music player loads YouTube videos
- Preset buttons trigger correct API calls

---

### Phase 4: Integration & Testing (Day -1 Afternoon)
**Priority**: End-to-end flow + comprehensive testing + documentation

**Agent Sequence**:
1. **Integration Specialist** → Connect frontend to backend
2. **Testing & QA Specialist** → Complete test suite and coverage
3. **Documentation & Integration Specialist** → Complete all documentation
4. **All Agents** → Bug fixes and polish

**Deliverables**:
- [ ] Frontend successfully calls backend API
- [ ] Agent responses update UI correctly
- [ ] All preset scenarios work
- [ ] Sleep detection flow complete
- [ ] Data logging functional
- [ ] Error handling graceful
- [ ] Unit test coverage >80% on critical paths
- [ ] All documentation complete (API, Setup, Architecture)
- [ ] Code coverage report generated

**Testing Checklist**:
```
Test Scenarios:
□ Sleeping (HR: 40-50, M: M1, Age: 0-1) → Warm dim light + lullaby
□ Active Play (HR: 90-110, M: M4, Age: 7-10) → Bright colorful + upbeat
□ Anxiety (HR: 70-90, M: M2, Age: 10-15, Context: Anxiety) → Calm blue + soft
□ Invalid state (HR: 40-50, M: M5) → Blocked with warning
□ Sleep timer (HR: 40-50, M: M1 for 10+ min) → 15-min fade to off

Unit Tests:
□ pytest backend/tests/ -v --cov
□ Coverage >80% for state_manager, agents, api
□ All tests pass

Documentation:
□ README.md complete
□ API.md has all endpoints documented
□ SETUP.md has step-by-step instructions
□ ARCHITECTURE.md has diagrams
```

---

### Phase 5: Deployment (Day -1 Evening)
**Priority**: Deploy to GCP

**Agent Sequence**:
1. **DevOps Specialist** → Deploy backend to Cloud Run
2. **DevOps Specialist** → Deploy frontend to Firebase
3. **Integration Specialist** → Test deployed system

**Deliverables**:
- [ ] Backend deployed and accessible
- [ ] Frontend deployed and accessible
- [ ] All environment variables configured
- [ ] Vertex AI agents accessible from Cloud Run
- [ ] System tested on public URLs

---

### Phase 6: Hackathon Day
**Priority**: Polish + presentation

**Morning (Hours 1-4)**:
- Fine-tune agent prompts
- Improve UI polish
- Fix any edge cases
- Test all scenarios

**Afternoon (Hours 5-7)**:
- Create presentation slides
- Record backup demo video
- Rehearse demo script
- Prepare for questions

**Presentation (Hours 8-10)**:
- Live demo
- Architecture explanation
- Q&A with judges

---

## 🎯 CRITICAL SUCCESS CRITERIA

### Must-Have Features
1. ✅ **State Validation**: HR-movement correlation enforced
2. ✅ **Multi-Agent System**: 4 agents working together
3. ✅ **Lamp Visualization**: Smooth color/lux transitions
4. ✅ **Music Player**: Shows songs + plays via YouTube
5. ✅ **Preset Scenarios**: At least 5 working presets
6. ✅ **Sleep Detection**: 10-min rule → 15-min fade

### Nice-to-Have Features
- Enhanced sleep logic (pre-sleep, wake transition)
- Data logging with export
- Agent reasoning display
- Mobile responsiveness

### Demo Requirements
- System loads in < 5 seconds
- Agent response in < 8 seconds
- No crashes during demo
- All 5 presets work flawlessly

---

## 🔧 DEBUGGING PROTOCOLS

### Common Issues & Solutions

**Issue**: Vertex AI Agent fails to respond
```python
# Solution 1: Check API quotas
# Solution 2: Implement retry logic with exponential backoff
# Solution 3: Add timeout handling (10 second max)
# Solution 4: Fallback to rule-based system
```

**Issue**: YouTube API quota exceeded
```python
# Solution 1: Cache video IDs
# Solution 2: Use pre-selected video IDs
# Solution 3: Show Spotify metadata only
```

**Issue**: Frontend doesn't update after API call
```javascript
// Solution 1: Check state update in React
// Solution 2: Verify API response format
// Solution 3: Add console.log at each step
// Solution 4: Check CORS configuration
```

**Issue**: Lamp animation stutters
```css
/* Solution 1: Use CSS transitions instead of JS
 * Solution 2: Use transform instead of position
 * Solution 3: Enable hardware acceleration
 * Solution 4: Reduce glow blur radius
 */
```

---

## 📊 AGENT HANDOFF PROTOCOL

When one agent completes their task and hands off to the next:

**Completion Checklist**:
- [ ] All code is committed and pushed
- [ ] Tests pass (if applicable)
- [ ] Documentation updated
- [ ] Next agent tagged with clear instructions

**Handoff Message Template**:
```
@[Next Agent Name]

Completed: [Task description]
Status: ✅ Done / ⚠️ Partial / ❌ Blocked

Files Changed:
- path/to/file1.py (new feature X)
- path/to/file2.js (bug fix Y)

Next Steps:
1. [Specific task 1]
2. [Specific task 2]

Blockers:
- [Any issues for next agent to be aware of]

Testing Done:
- [What was tested]

Notes:
- [Any important context]
```

---

## 🚀 QUICK START COMMANDS

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
uvicorn main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
cp .env.example .env
# Edit .env with backend URL
npm start
```

### Deploy Backend
```bash
cd deployment
./backend-deploy.sh
```

### Deploy Frontend
```bash
cd deployment
./frontend-deploy.sh
```

---

## 📝 CODE QUALITY STANDARDS

### Python (Backend)
```python
# ✅ Good Example
from typing import Optional
from pydantic import BaseModel, Field

class PatientState(BaseModel):
    """Represents the current state of a patient.
    
    Attributes:
        age_group: Patient age category (0-1, 1-3, 3-7, 7-10, 10-15)
        heart_rate_bin: HR bin index (0-4)
        movement_bin: Movement level (0-4, M1-M5)
        medical_context: Medical condition context
    """
    age_group: str = Field(..., description="Age category")
    heart_rate_bin: int = Field(..., ge=0, le=4, description="HR bin")
    movement_bin: int = Field(..., ge=0, le=4, description="Movement bin")
    medical_context: Optional[str] = Field(default="typical")
    
    def validate_correlation(self) -> bool:
        """Validates HR-movement correlation.
        
        Returns:
            True if correlation is valid (within ±1 bin)
        """
        return abs(self.heart_rate_bin - self.movement_bin) <= 1
```

### JavaScript (Frontend)
```javascript
// ✅ Good Example
import React, { useState, useEffect, useCallback } from 'react';
import PropTypes from 'prop-types';

/**
 * LampVisualizer Component
 * Displays an animated lamp that changes color and brightness
 * 
 * @param {string} color - Hex color code
 * @param {number} lux - Illuminance (0-10000)
 * @param {string} reasoning - Agent's reasoning text
 */
const LampVisualizer = ({ color, lux, reasoning }) => {
  const [glowIntensity, setGlowIntensity] = useState(0);
  
  useEffect(() => {
    setGlowIntensity(lux / 10000);
  }, [lux]);
  
  const lampStyle = useCallback(() => ({
    background: `radial-gradient(circle, ${color} 0%, ${darken(color)} 100%)`,
    boxShadow: `0 0 ${60 * glowIntensity}px ${color}`,
    transition: 'all 2s ease-in-out'
  }), [color, glowIntensity]);
  
  return (
    <div className="lamp-container">
      <div style={lampStyle()} className="lamp" />
      <p className="lamp-info">{reasoning}</p>
    </div>
  );
};

LampVisualizer.propTypes = {
  color: PropTypes.string.isRequired,
  lux: PropTypes.number.isRequired,
  reasoning: PropTypes.string
};

export default LampVisualizer;
```

---

## 🎤 DEMO SCRIPT (For Presentation)

### Opening (30 seconds)
"Hi, I'm [Name]. We've built an AI-driven ambient control system for pediatric patients using Google's Vertex AI and Gemini 2.5. Our system uses a multi-agent architecture to intelligently control lighting and music based on patient state."

### Architecture Explanation (1 minute)
"We have 4 specialized AI agents:
1. Safety Monitor - validates physiological states
2. Environment Agent - decides lighting parameters
3. Music Therapist - selects age-appropriate music
4. Maestro Agent - orchestrates everything using Gemini 2.5

The system runs on Cloud Run with a React frontend on Firebase."

### Live Demo (2 minutes)
"Let me show you a few scenarios:

1. **Sleeping Infant**: HR 40-50, minimal movement → warm dim light + lullaby
2. **Active Child Playing**: HR 90-110, high movement → bright colors + upbeat music
3. **Anxious Teen**: Anxiety context → calming blue light + soft music
4. **Sleep Detection**: Watch as the system detects sleep and fades out over 15 minutes"

### Technical Highlights (1 minute)
"Key technical features:
- Real-time state validation prevents invalid HR-movement combinations
- Hybrid music system uses Spotify metadata + YouTube playback
- Multi-agent orchestration with function calling
- Data logging for clinical insights
- All running on GCP with Vertex AI"

### Q&A Prep
**Expected Questions**:
- "How do the agents communicate?"
  → Function calling pattern, Maestro coordinates specialists
  
- "What happens if APIs fail?"
  → Graceful fallbacks, cached responses, rule-based backup
  
- "How does sleep detection work?"
  → 10-minute threshold of low HR + minimal movement
  
- "Can this scale to real hospitals?"
  → Yes, designed for Cloud Run autoscaling, Firestore for data

---

## 🎯 AGENT-SPECIFIC INSTRUCTIONS

### For Project Setup & Configuration Specialist Agent
**Start Here**:
1. This is THE FIRST agent - you set up everything
2. Create directory structure BEFORE any other agent starts
3. Define all environment variables upfront
4. Pin dependency versions for reproducibility
5. Document every configuration option

**Priority Order**:
1. Create folder structure (highest priority)
2. Write config.py with validation
3. Create requirements.txt
4. Write .env.example
5. Initialize git and .gitignore
6. Write setup README.md

**Critical Validations**:
- Ensure GCP_PROJECT_ID is set
- Verify all required APIs are documented
- Check that sensitive data never goes in git
- Test that config loads without errors

---

### For Backend Architect Agent
**Start Here**:
1. Wait for Agent 0 to complete project structure
2. Read the entire CLAUDE.md first
3. Focus on Phase 1 tasks
4. Create all model files before services
5. Implement state validation with comprehensive tests
6. Tag Music Integration Specialist when database structure is ready

**Priority Files**:
- `backend/models/schemas.py` (most important)
- `backend/services/state_manager.py`
- `backend/main.py`

---

### For Vertex AI Agent Specialist
**Start Here**:
1. Review medical context section carefully
2. Study music therapy principles
3. Design agent prompts with examples
4. Implement function calling schema first
5. Test each agent independently before orchestration

**Critical Prompts**:
Each agent needs a detailed system prompt. Include:
- Role and purpose
- Medical/therapeutic knowledge
- Input/output format
- Examples (at least 2 per agent)
- Safety considerations

---

### For Music Integration Specialist
**Start Here**:
1. Create music_database.json following the structure
2. Include 10+ songs per age group
3. Tag songs with energy, tempo, therapeutic properties
4. Test Spotify API calls with example queries
5. Implement hybrid search carefully

**Database Requirements**:
- 100+ songs total
- Cover all 5 age groups
- 5 activity levels each
- 4 medical contexts
- Include: title, artist, genre, energy, tempo, therapeutic_tags

---

### For Frontend Developer Agent
**Start Here**:
1. Set up React project with Tailwind
2. Create component structure first
3. Build LampVisualizer first (most complex)
4. Test each component independently
5. Integrate with mock API before real backend

**Design System**:
- Colors: Use medical-safe palette (avoid harsh reds)
- Fonts: Clear, accessible (Inter or Roboto)
- Spacing: Consistent (Tailwind's default scale)
- Animations: Smooth (2-3s transitions)

---

### For Integration & Testing Specialist
**Start Here**:
1. Wait for backend + frontend basics
2. Create API client wrapper first
3. Test each endpoint independently
4. Build integration tests for critical flows
5. Create comprehensive testing checklist

**Test Priority**:
1. State validation (most critical)
2. Agent orchestration
3. Music API calls
4. Frontend-backend integration
5. Preset scenarios

---

### For DevOps & Deployment Specialist
**Start Here**:
1. Set up GCP project immediately
2. Configure all APIs in parallel with development
3. Create Dockerfile early for testing
4. Prepare deployment scripts before hackathon day
5. Document all environment variables

**GCP Checklist**:
- [ ] Project created
- [ ] Billing enabled
- [ ] Vertex AI API enabled
- [ ] Cloud Run API enabled
- [ ] Cloud Build API enabled
- [ ] Secret Manager configured
- [ ] Service account created
- [ ] Firebase project linked

---

### For Documentation & Integration Specialist
**Start Here**:
1. Begin documentation early - don't wait until the end
2. Document as features are completed
3. Focus on API docs first (needed for integration)
4. Create architecture diagrams using Mermaid
5. Ensure all components can communicate

**Priority Order**:
1. API.md (critical for frontend-backend integration)
2. SETUP.md (needed for team to get started)
3. ARCHITECTURE.md (useful for presentation)
4. README.md (main entry point)
5. TROUBLESHOOTING.md (helpful for debugging)

**Integration Verification**:
- Check that API request/response formats match between frontend and backend
- Verify agent function signatures are consistent
- Test that all environment variables are documented
- Ensure deployment steps are complete

---

### For Testing & QA Specialist
**Start Here**:
1. Set up test framework in Phase 2 (parallel with agent development)
2. Write unit tests for each component as it's completed
3. Focus on critical path coverage first (state validation, agents)
4. Use mocks for external dependencies (Vertex AI, APIs)
5. Aim for >80% coverage on business logic

**Testing Priority**:
1. State validation (most critical - test all edge cases)
2. Agent function calling logic
3. Music service functions
4. API endpoint unit tests
5. Frontend component tests

**Test Organization**:
```
backend/tests/
├── conftest.py          # Shared fixtures
├── test_state_manager.py    # Critical logic tests
├── test_agents/
│   ├── test_maestro.py
│   ├── test_safety_monitor.py
│   ├── test_environment.py
│   └── test_music_therapist.py
├── test_music_service.py
└── test_api.py

frontend/src/components/__tests__/
├── StateController.test.jsx
├── LampVisualizer.test.jsx
└── MusicPlayer.test.jsx
```

**Coverage Goals**:
- State validation: 100%
- Agent logic: >90%
- Music service: >85%
- API endpoints: >85%
- Frontend components: >70%

---

## 🆘 EMERGENCY PROTOCOLS

### If System Crashes During Demo
1. **Stay Calm**: Judges understand technical issues
2. **Switch to Backup**: Show recorded demo video
3. **Explain Architecture**: Use slides to show what should happen
4. **Debug Live**: If simple fix (refresh, restart), do it quickly

### If Vertex AI Quota Exceeded
```python
# Use this fallback implementation
def rule_based_fallback(age, hr_bin, movement_bin, context):
    """Simple rule-based system if agents fail"""
    # Map states to outputs directly
    # Show this code to judges - demonstrates engineering thinking
```

### If Time Runs Out
**Minimum Viable Demo**:
- State controller working
- At least 1 preset scenario
- Lamp shows color changes
- Music shows song selection (even without playback)
- Clear explanation of architecture

---

## 📚 ADDITIONAL RESOURCES

### Key Documentation Links
- Vertex AI Agents: https://cloud.google.com/vertex-ai/docs/generative-ai/agents
- Gemini API: https://ai.google.dev/docs
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Tailwind CSS: https://tailwindcss.com/docs

### Medical Context Research
- Pediatric heart rate norms: https://www.ncbi.nlm.nih.gov/books/NBK493192/
- Music therapy principles: https://www.musictherapy.org/
- Color psychology in healthcare: (research papers)
- Hospital lighting standards: (IES guidelines)

### Inspiration
- Philips Hue Healthcare: Smart lighting in medical settings
- Music therapy studies: Search "pediatric music therapy outcomes"
- Ambient intelligence: "ambient assisted living" research

---

## ✅ FINAL CHECKLIST (Before Hackathon)

### Day -3 Evening
- [ ] Project structure complete
- [ ] State validation working
- [ ] Music database created
- [ ] GCP project configured

### Day -2 Evening
- [ ] All 4 agents implemented
- [ ] Music service working
- [ ] API endpoints exposed
- [ ] Agent orchestration tested

### Day -1 Evening
- [ ] Frontend components complete
- [ ] Backend deployed to Cloud Run
- [ ] Frontend deployed to Firebase
- [ ] End-to-end testing done
- [ ] Demo script prepared
- [ ] Backup video recorded

### Hackathon Day Morning
- [ ] System fully operational
- [ ] All presets tested
- [ ] Presentation slides ready
- [ ] Team roles assigned

---

## 🎊 SUCCESS DEFINITION

Your hackathon demo is successful if:

1. ✅ Live demo runs without crashing
2. ✅ All 5 preset scenarios work
3. ✅ Judges understand the multi-agent architecture
4. ✅ UI is polished and impressive
5. ✅ You can answer technical questions confidently
6. ✅ System demonstrates real clinical value

**Remember**: Judges value innovation, technical complexity, and practical applicability. Your multi-agent system on Vertex AI with a polished UI hits all three!

---

## 💬 COMMUNICATION BETWEEN AGENTS

When agents need to collaborate:

**Example Handoff**:
```
@Frontend-Developer

The backend is ready! Here's what you need:

API Base URL: http://localhost:8000
Endpoints:
- POST /api/orchestrate
  Request: {age_group, heart_rate_bin, movement_bin, medical_context}
  Response: {light: {color, lux, reasoning}, music: {title, artist, youtube_id, volume, reasoning}}

- GET /api/presets
  Returns: List of preset scenarios

- POST /api/log
  Logs activity for analytics

CORS is configured for localhost:3000.

Test with: curl -X POST http://localhost:8000/api/orchestrate -H "Content-Type: application/json" -d '{"age_group":"3-7","heart_rate_bin":2,"movement_bin":2,"medical_context":"typical"}'

Next: Build StateController component that calls /api/orchestrate

Blockers: None
```

---

## 🏁 READY TO START?

**First Agent to Start**: Project Setup & Configuration Specialist (Agent 0)  
**First Task**: Create complete project structure and configuration  
**First Commands**: 
```bash
# Agent 0 creates the structure
mkdir -p hackathon-patient-ambient
cd hackathon-patient-ambient
mkdir -p backend/{agents,services,models,api,data,tests}
mkdir -p frontend/src/{components,services,utils}
mkdir -p deployment docs

# Create essential files
touch backend/config.py
touch backend/requirements.txt
touch .env.example
touch .gitignore
```

**Second Agent**: Backend Architect (Agent 1)  
**After**: Agent 0 completes project structure

**Agent Sequence for Day -3**:
1. Agent 0: Project Setup (2 hours)
2. Agent 1: Backend Architecture (2 hours)
3. Agent 3: Music Database (2 hours)
4. Agent 6: DevOps Setup (2 hours)

**Good luck! You've got this! 🚀**

---

*Last Updated: 2024-11-18*
*Project Timeline: 3 days prep + 1 day hackathon*
*Target: Win the hackathon with an impressive AI-driven healthcare demo*
