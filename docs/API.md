# BeatSuite API Reference

**Version**: 1.0.0
**Base URL**: `http://localhost:8000` (development) | `https://your-app.run.app` (production)
**Protocol**: REST
**Format**: JSON
**Authentication**: None (hackathon demo)

---

## Table of Contents

- [Overview](#overview)
- [API Endpoints](#api-endpoints)
  - [Health & Status](#health--status)
  - [State Validation](#state-validation)
  - [Orchestration](#orchestration)
  - [Presets](#presets)
  - [Activities](#activities)
- [Data Models](#data-models)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Examples](#examples)

---

## Overview

The BeatSuite API provides endpoints for orchestrating therapeutic lighting and music in pediatric hospital rooms using AI-driven multi-agent systems. The API uses Vertex AI with Gemini 2.5 for intelligent decision-making.

**Key Features**:
- Real-time patient state validation
- Multi-agent AI orchestration (Maestro, Safety Monitor, Environment Agent, Music Therapist)
- HR-movement correlation enforcement
- Sleep detection algorithms
- Age-appropriate content selection

**Technology Stack**:
- **Framework**: FastAPI (Python)
- **AI Platform**: Google Vertex AI
- **Models**: Gemini 2.5 Pro/Flash
- **Deployment**: Google Cloud Run

---

## API Endpoints

### Health & Status

#### GET /health

**Description**: Health check endpoint for monitoring service availability.

**Request**:
```http
GET /health HTTP/1.1
Host: localhost:8000
```

**Response** (200 OK):
```json
{
  "status": "healthy",
  "timestamp": "2025-11-19T23:00:00.000Z",
  "version": "1.0.0"
}
```

**Response Fields**:
- `status` (string): Service health status (`"healthy"` or `"degraded"`)
- `timestamp` (string): ISO 8601 timestamp
- `version` (string): API version

**Status Codes**:
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is down or degraded

**cURL Example**:
```bash
curl -X GET http://localhost:8000/health
```

---

#### GET /status

**Description**: Detailed system status including AI service connectivity.

**Request**:
```http
GET /status HTTP/1.1
Host: localhost:8000
```

**Response** (200 OK):
```json
{
  "api_status": "operational",
  "vertex_ai_status": "connected",
  "music_service_status": "operational",
  "timestamp": "2025-11-19T23:00:00.000Z",
  "uptime_seconds": 3600,
  "request_count": 150,
  "version": "1.0.0"
}
```

**Response Fields**:
- `api_status` (string): Overall API status
- `vertex_ai_status` (string): Vertex AI connection status
- `music_service_status` (string): Music service status
- `timestamp` (string): ISO 8601 timestamp
- `uptime_seconds` (number): Server uptime in seconds
- `request_count` (number): Total requests processed
- `version` (string): API version

**Status Codes**:
- `200 OK`: Status retrieved successfully
- `500 Internal Server Error`: Cannot determine status

**cURL Example**:
```bash
curl -X GET http://localhost:8000/status
```

---

### State Validation

#### POST /validate

**Description**: Validates patient state for physiological correctness (HR-movement correlation).

**Request**:
```http
POST /validate HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "age_group": "3-7",
  "heart_rate": "70-90",
  "movement": "M3",
  "medical_context": "typical"
}
```

**Request Body** (`PatientState`):
- `age_group` (string, required): Age category
  - Valid values: `"0-1"`, `"1-3"`, `"3-7"`, `"7-10"`, `"10-15"`
- `heart_rate` (string, required): Heart rate bin
  - Valid values: `"40-50"`, `"50-70"`, `"70-90"`, `"90-110"`, `"110-130"`
- `movement` (string, required): Movement level
  - Valid values: `"M1"`, `"M2"`, `"M3"`, `"M4"`, `"M5"`
- `medical_context` (string, optional): Medical condition
  - Valid values: `"typical"`, `"anxiety"`, `"post_surgery"`, `"pain"`, `"nausea"`, `"insomnia"`, `"agitation"`
  - Default: `"typical"`

**Response** (200 OK) - Valid State:
```json
{
  "is_valid": true,
  "message": "Patient state is physiologically valid",
  "hr_bin": 2,
  "movement_bin": 2,
  "correlation_check": "passed"
}
```

**Response** (200 OK) - Invalid State:
```json
{
  "is_valid": false,
  "message": "Invalid state: HR bin 0 (40-50 BPM) and Movement bin 4 (M5) must be within ±1 bin",
  "hr_bin": 0,
  "movement_bin": 4,
  "correlation_check": "failed"
}
```

**Validation Rules**:
1. **HR-Movement Correlation**: Heart rate bin and movement bin must be within ±1 of each other
   - HR BIN 0 (40-50) → Movement M1 or M2 only
   - HR BIN 1 (50-70) → Movement M1, M2, or M3
   - HR BIN 2 (70-90) → Movement M1, M2, M3, or M4
   - HR BIN 3 (90-110) → Movement M2, M3, M4, or M5
   - HR BIN 4 (110-130) → Movement M3, M4, or M5 only

**Status Codes**:
- `200 OK`: Validation completed (check `is_valid` field)
- `400 Bad Request`: Invalid input format
- `422 Unprocessable Entity`: Invalid enum values

**cURL Example**:
```bash
curl -X POST http://localhost:8000/validate \
  -H "Content-Type: application/json" \
  -d '{
    "age_group": "3-7",
    "heart_rate": "70-90",
    "movement": "M3",
    "medical_context": "typical"
  }'
```

---

### Orchestration

#### POST /orchestrate

**Description**: Main orchestration endpoint. Analyzes patient state and returns AI-generated lighting and music recommendations.

**Request**:
```http
POST /orchestrate HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-Correlation-ID: 1700000000000-abc123

{
  "age_group": "3-7",
  "heart_rate": "70-90",
  "movement": "M3",
  "medical_context": "anxiety"
}
```

**Request Headers**:
- `Content-Type`: `application/json` (required)
- `X-Correlation-ID`: Unique request identifier (optional, auto-generated if not provided)

**Request Body** (`OrchestrationRequest`):
- Same as `/validate` endpoint (see above)

**Response** (200 OK):
```json
{
  "patient_state": {
    "age_group": "3-7",
    "heart_rate": "70-90",
    "movement": "M3",
    "medical_context": "anxiety"
  },
  "safety": {
    "is_valid": true,
    "message": "Patient state is safe and valid",
    "checks_performed": ["hr_movement_correlation", "age_appropriateness"]
  },
  "light": {
    "color": "#4FC3F7",
    "lux": 300,
    "color_name": "Calm Blue",
    "reasoning": "Soft blue light at moderate intensity helps reduce anxiety and promote relaxation in children. The 300 lux provides adequate illumination for activities while maintaining a calming atmosphere."
  },
  "music": {
    "primary_track": {
      "title": "Peaceful Piano",
      "artist": "Relaxing Music",
      "youtube_id": "dQw4w9WgXcQ",
      "genre": "ambient",
      "tempo_bpm": 65,
      "energy_level": "low",
      "therapeutic_tags": ["calming", "anxiety-relief", "soothing"],
      "reasoning": "Slow tempo piano music with minimal variation helps calm anxious children and provides gentle auditory stimulation."
    },
    "tracks": [
      {
        "title": "Peaceful Piano",
        "artist": "Relaxing Music",
        "youtube_id": "dQw4w9WgXcQ",
        "genre": "ambient",
        "tempo_bpm": 65,
        "energy_level": "low",
        "therapeutic_tags": ["calming", "anxiety-relief", "soothing"]
      },
      {
        "title": "Nature Sounds",
        "artist": "Nature Audio",
        "youtube_id": "xyz7890abcd",
        "genre": "nature",
        "tempo_bpm": 60,
        "energy_level": "very_low",
        "therapeutic_tags": ["calming", "sleep", "nature"]
      }
    ],
    "volume": 25,
    "reasoning": "Low volume (25%) reduces sensory overload for anxious patients. Gentle background music provides comfort without overstimulation."
  },
  "summary": "Created a calming environment for anxious 3-7 year old with soft blue lighting (300 lux) and peaceful piano music (25% volume). The combination supports anxiety reduction and emotional regulation.",
  "timestamp": "2025-11-19T23:00:00.000Z",
  "correlation_id": "1700000000000-abc123",
  "processing_time_ms": 2340
}
```

**Response Fields**:

**`safety` object**:
- `is_valid` (boolean): Whether state is physiologically valid
- `message` (string): Safety check result message
- `checks_performed` (array): List of validation checks

**`light` object**:
- `color` (string): Hex color code (e.g., `"#4FC3F7"`)
- `lux` (number): Illuminance in lux (0-1000)
- `color_name` (string): Human-readable color name
- `reasoning` (string): AI explanation for light choice

**`music` object**:
- `primary_track` (object): Main recommended track
  - `title` (string): Song title
  - `artist` (string): Artist name
  - `youtube_id` (string): 11-character YouTube video ID
  - `genre` (string): Music genre
  - `tempo_bpm` (number): Beats per minute
  - `energy_level` (string): Energy level (`"very_low"`, `"low"`, `"medium"`, `"high"`, `"very_high"`)
  - `therapeutic_tags` (array): Therapeutic properties
  - `reasoning` (string): Why this track was selected
- `tracks` (array): Full playlist (2-5 tracks)
- `volume` (number): Recommended volume (0-100)
- `reasoning` (string): Overall music selection reasoning

**`summary` (string)**: High-level orchestration summary

**`timestamp` (string)**: ISO 8601 timestamp

**`correlation_id` (string)**: Request correlation ID

**`processing_time_ms` (number)**: AI processing time in milliseconds

**Status Codes**:
- `200 OK`: Orchestration successful
- `400 Bad Request`: Invalid request format
- `422 Unprocessable Entity`: Invalid patient state
- `500 Internal Server Error`: AI service failure
- `503 Service Unavailable`: Vertex AI unavailable
- `408 Request Timeout`: AI processing timeout (>30s)

**Error Response Example**:
```json
{
  "detail": "Invalid state: HR bin 0 (40-50 BPM) and Movement bin 4 (M5) must be within ±1 bin",
  "status_code": 422,
  "correlation_id": "1700000000000-abc123",
  "timestamp": "2025-11-19T23:00:00.000Z"
}
```

**cURL Example**:
```bash
curl -X POST http://localhost:8000/orchestrate \
  -H "Content-Type: application/json" \
  -H "X-Correlation-ID: my-request-123" \
  -d '{
    "age_group": "3-7",
    "heart_rate": "70-90",
    "movement": "M3",
    "medical_context": "anxiety"
  }'
```

**Python Example**:
```python
import requests

response = requests.post(
    "http://localhost:8000/orchestrate",
    json={
        "age_group": "3-7",
        "heart_rate": "70-90",
        "movement": "M3",
        "medical_context": "anxiety"
    },
    headers={"X-Correlation-ID": "my-request-123"}
)

data = response.json()
print(f"Light: {data['light']['color']} at {data['light']['lux']} lux")
print(f"Music: {data['music']['primary_track']['title']} at {data['music']['volume']}% volume")
```

**JavaScript Example**:
```javascript
const response = await fetch('http://localhost:8000/orchestrate', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-Correlation-ID': 'my-request-123'
  },
  body: JSON.stringify({
    age_group: '3-7',
    heart_rate: '70-90',
    movement: 'M3',
    medical_context: 'anxiety'
  })
});

const data = await response.json();
console.log(`Light: ${data.light.color} at ${data.light.lux} lux`);
console.log(`Music: ${data.music.primary_track.title} at ${data.music.volume}% volume`);
```

---

### Presets

#### GET /presets

**Description**: Retrieves pre-configured patient scenario presets for quick testing and demonstration.

**Request**:
```http
GET /presets HTTP/1.1
Host: localhost:8000
```

**Response** (200 OK):
```json
[
  {
    "id": "sleeping_infant",
    "name": "Sleeping Infant",
    "description": "0-1 year old infant in deep sleep",
    "icon": "👶",
    "patient_state": {
      "age_group": "0-1",
      "heart_rate": "40-50",
      "movement": "M1",
      "medical_context": "typical"
    },
    "expected_output": {
      "light_color": "warm_amber",
      "light_lux": 50,
      "music_genre": "lullaby",
      "volume": 15
    }
  },
  {
    "id": "resting_toddler",
    "name": "Resting Toddler",
    "description": "1-3 year old toddler resting quietly",
    "icon": "🧒",
    "patient_state": {
      "age_group": "1-3",
      "heart_rate": "50-70",
      "movement": "M2",
      "medical_context": "typical"
    },
    "expected_output": {
      "light_color": "soft_yellow",
      "light_lux": 200,
      "music_genre": "nursery_rhyme",
      "volume": 25
    }
  },
  {
    "id": "active_child",
    "name": "Active Child",
    "description": "7-10 year old child engaged in play",
    "icon": "⚽",
    "patient_state": {
      "age_group": "7-10",
      "heart_rate": "90-110",
      "movement": "M4",
      "medical_context": "typical"
    },
    "expected_output": {
      "light_color": "bright_white",
      "light_lux": 600,
      "music_genre": "upbeat_pop",
      "volume": 40
    }
  },
  {
    "id": "anxious_teen",
    "name": "Anxious Teen",
    "description": "10-15 year old teen experiencing anxiety",
    "icon": "😰",
    "patient_state": {
      "age_group": "10-15",
      "heart_rate": "70-90",
      "movement": "M2",
      "medical_context": "anxiety"
    },
    "expected_output": {
      "light_color": "calm_blue",
      "light_lux": 300,
      "music_genre": "ambient",
      "volume": 25
    }
  },
  {
    "id": "post_surgery",
    "name": "Post-Surgery Recovery",
    "description": "3-7 year old recovering from surgery",
    "icon": "🏥",
    "patient_state": {
      "age_group": "3-7",
      "heart_rate": "50-70",
      "movement": "M1",
      "medical_context": "post_surgery"
    },
    "expected_output": {
      "light_color": "warm_pink",
      "light_lux": 150,
      "music_genre": "classical",
      "volume": 20
    }
  }
]
```

**Response Fields** (array of preset objects):
- `id` (string): Unique preset identifier
- `name` (string): Display name
- `description` (string): Scenario description
- `icon` (string): Emoji icon
- `patient_state` (object): Pre-configured patient state
- `expected_output` (object): Expected orchestration results (for testing)

**Status Codes**:
- `200 OK`: Presets retrieved successfully
- `500 Internal Server Error`: Cannot load presets

**cURL Example**:
```bash
curl -X GET http://localhost:8000/presets
```

**Usage Example**:
```javascript
// Fetch presets
const presets = await fetch('http://localhost:8000/presets').then(r => r.json());

// Use a preset for orchestration
const anxiousTeen = presets.find(p => p.id === 'anxious_teen');
const result = await fetch('http://localhost:8000/orchestrate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(anxiousTeen.patient_state)
}).then(r => r.json());
```

---

### Activities

#### GET /activities

**Description**: Retrieves activity log history (if persistence is implemented).

**Note**: This endpoint may not be implemented in the hackathon version. Activity logging is typically handled client-side.

**Request**:
```http
GET /activities HTTP/1.1
Host: localhost:8000
```

**Query Parameters**:
- `limit` (number, optional): Maximum number of activities to return (default: 50)
- `offset` (number, optional): Pagination offset (default: 0)
- `filter` (string, optional): Filter by status (`"valid"`, `"invalid"`, `"all"`)

**Response** (200 OK):
```json
{
  "activities": [
    {
      "id": "activity-123",
      "timestamp": "2025-11-19T23:00:00.000Z",
      "patient_state": {
        "age_group": "3-7",
        "heart_rate": "70-90",
        "movement": "M3",
        "medical_context": "anxiety"
      },
      "safety": {
        "is_valid": true,
        "message": "Valid state"
      },
      "light": {
        "color": "#4FC3F7",
        "lux": 300
      },
      "music": {
        "primary_track": {
          "title": "Peaceful Piano",
          "artist": "Relaxing Music"
        },
        "volume": 25
      },
      "summary": "Calming environment created"
    }
  ],
  "total": 150,
  "limit": 50,
  "offset": 0
}
```

**Status Codes**:
- `200 OK`: Activities retrieved successfully
- `501 Not Implemented`: Endpoint not available in this version

**cURL Example**:
```bash
curl -X GET "http://localhost:8000/activities?limit=10&filter=valid"
```

---

## Data Models

### PatientState

```typescript
{
  age_group: "0-1" | "1-3" | "3-7" | "7-10" | "10-15",
  heart_rate: "40-50" | "50-70" | "70-90" | "90-110" | "110-130",
  movement: "M1" | "M2" | "M3" | "M4" | "M5",
  medical_context?: "typical" | "anxiety" | "post_surgery" | "pain" | "nausea" | "insomnia" | "agitation"
}
```

### OrchestrationResponse

```typescript
{
  patient_state: PatientState,
  safety: {
    is_valid: boolean,
    message: string,
    checks_performed?: string[]
  },
  light: {
    color: string,          // Hex color code
    lux: number,            // 0-1000
    color_name?: string,
    reasoning: string
  },
  music: {
    primary_track: MusicTrack,
    tracks: MusicTrack[],
    volume: number,         // 0-100
    reasoning: string
  },
  summary: string,
  timestamp: string,
  correlation_id?: string,
  processing_time_ms?: number
}
```

### MusicTrack

```typescript
{
  title: string,
  artist: string,
  youtube_id: string,       // 11-character YouTube ID
  genre: string,
  tempo_bpm: number,
  energy_level: "very_low" | "low" | "medium" | "high" | "very_high",
  therapeutic_tags: string[],
  reasoning?: string
}
```

### PresetScenario

```typescript
{
  id: string,
  name: string,
  description: string,
  icon: string,
  patient_state: PatientState,
  expected_output?: {
    light_color: string,
    light_lux: number,
    music_genre: string,
    volume: number
  }
}
```

---

## Error Handling

### Error Response Format

All error responses follow this structure:

```json
{
  "detail": "Error message describing what went wrong",
  "status_code": 400,
  "correlation_id": "1700000000000-abc123",
  "timestamp": "2025-11-19T23:00:00.000Z",
  "error_type": "ValidationError"
}
```

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid request format or missing fields |
| 404 | Not Found | Endpoint not found |
| 422 | Unprocessable Entity | Invalid data values (e.g., invalid enum, failed validation) |
| 500 | Internal Server Error | Unexpected server error |
| 503 | Service Unavailable | External service (Vertex AI, Music API) unavailable |
| 408 | Request Timeout | Request took too long (>30s) |

### Common Error Scenarios

**Invalid Patient State**:
```json
{
  "detail": "Invalid state: HR bin 0 (40-50 BPM) and Movement bin 4 (M5) must be within ±1 bin",
  "status_code": 422
}
```

**Invalid Enum Value**:
```json
{
  "detail": "Invalid age_group. Must be one of: 0-1, 1-3, 3-7, 7-10, 10-15",
  "status_code": 422
}
```

**Vertex AI Timeout**:
```json
{
  "detail": "AI agent processing timeout. Please try again.",
  "status_code": 408
}
```

**Vertex AI Unavailable**:
```json
{
  "detail": "AI service temporarily unavailable. Using fallback recommendations.",
  "status_code": 503
}
```

---

## Rate Limiting

**Current Implementation**: No rate limiting (hackathon demo)

**Production Recommendations**:
- 10 requests per minute per IP
- 100 requests per hour per IP
- Burst allowance: 20 requests

**Rate Limit Headers** (when implemented):
```http
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1700000060
```

---

## Examples

### Complete Workflow Example

```python
import requests
import time

BASE_URL = "http://localhost:8000"

# 1. Check API health
health = requests.get(f"{BASE_URL}/health").json()
print(f"API Status: {health['status']}")

# 2. Get presets
presets = requests.get(f"{BASE_URL}/presets").json()
anxious_teen = next(p for p in presets if p['id'] == 'anxious_teen')
print(f"Using preset: {anxious_teen['name']}")

# 3. Validate state first (optional)
validation = requests.post(
    f"{BASE_URL}/validate",
    json=anxious_teen['patient_state']
).json()
print(f"State valid: {validation['is_valid']}")

# 4. Orchestrate environment
if validation['is_valid']:
    start = time.time()
    result = requests.post(
        f"{BASE_URL}/orchestrate",
        json=anxious_teen['patient_state'],
        headers={"X-Correlation-ID": f"demo-{int(time.time())}"}
    ).json()
    elapsed = time.time() - start

    print(f"\n=== Orchestration Result ===")
    print(f"Processing time: {elapsed:.2f}s")
    print(f"Light: {result['light']['color']} at {result['light']['lux']} lux")
    print(f"Music: {result['music']['primary_track']['title']} at {result['music']['volume']}%")
    print(f"Summary: {result['summary']}")
```

### Batch Testing Example

```bash
#!/bin/bash
# Test all presets

PRESETS=("sleeping_infant" "resting_toddler" "active_child" "anxious_teen" "post_surgery")

for preset_id in "${PRESETS[@]}"; do
    echo "Testing $preset_id..."

    # Get preset details
    preset=$(curl -s http://localhost:8000/presets | jq ".[] | select(.id==\"$preset_id\")")

    # Orchestrate
    result=$(echo "$preset" | jq '.patient_state' | curl -s -X POST \
        -H "Content-Type: application/json" \
        -d @- \
        http://localhost:8000/orchestrate)

    # Extract key info
    echo "  Light: $(echo "$result" | jq -r '.light.color') at $(echo "$result" | jq -r '.light.lux') lux"
    echo "  Music: $(echo "$result" | jq -r '.music.primary_track.title')"
    echo ""
done
```

---

## API Versioning

**Current Version**: v1.0.0 (unversioned URLs)

**Future Versioning Strategy** (when needed):
- URL-based: `/api/v1/orchestrate`, `/api/v2/orchestrate`
- Header-based: `Accept: application/vnd.beatsuite.v1+json`

---

## CORS Configuration

**Development**: All origins allowed (`*`)

**Production**: Restrict to specific domains:
```python
origins = [
    "https://beatsuite.web.app",
    "https://beatsuite.firebaseapp.com"
]
```

---

## WebSocket Support

**Status**: Not implemented in v1.0.0

**Future Enhancement**: Real-time updates for multi-room monitoring
- Endpoint: `ws://localhost:8000/ws/room/{room_id}`
- Use cases: Live heart rate monitoring, instant orchestration updates

---

## API Client Libraries

### JavaScript/TypeScript

See `frontend/src/services/api.js` for reference implementation.

### Python

```python
from typing import Dict, Any
import requests

class BeatSuiteClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()

    def orchestrate(self, patient_state: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate environment for given patient state."""
        response = self.session.post(
            f"{self.base_url}/orchestrate",
            json=patient_state,
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    def get_presets(self) -> list:
        """Get available presets."""
        response = self.session.get(f"{self.base_url}/presets")
        response.raise_for_status()
        return response.json()

# Usage
client = BeatSuiteClient()
result = client.orchestrate({
    "age_group": "3-7",
    "heart_rate": "70-90",
    "movement": "M3",
    "medical_context": "anxiety"
})
```

---

## Support & Feedback

**Issues**: Submit via GitHub repository
**Documentation**: https://github.com/your-org/beatsuite/docs
**Contact**: beatsuite-support@example.com

---

*Last Updated: 2025-11-19*
*API Version: 1.0.0*
*Documentation Version: 1.0.0*
