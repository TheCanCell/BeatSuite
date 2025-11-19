## Technology stack recap

Backend:

- **FastAPI** service (`backend/app`) with typed routes under `/api`.
- **LangChain** planner (`LangChainPlanner`) that narrates each environment change.
- **Google Agent Developer Kit** integration stub (`GoogleAgentClient`). When `BEAT_SUITE_GOOGLE_*` variables are provided the client can call the SDK; otherwise it emits deterministic pseudo-scores so the loop still works.

UI:

- **React + Vite** single-page storytelling site.
- **Tailwind CSS + shadcn-inspired primitives** for consistent theming.

Database:

- **Prisma (SQLite)** schema stored in `backend/prisma/schema.prisma`. The FastAPI service relies on `prisma-client-py` when a DB is available and falls back to an in-memory store if migrations have not run yet.

Hardware:

- Designed around a **Google Smart Watch** stream (represented in API payloads and the synthetic sensor generator inside `useBeatSuiteState`).
- Outputs target an **Adjust Light & Heat Controller**; the UI currently visualizes the scenes while the backend logs each light/music combination for future device integrations.

## Implementation map

| Area | Files | Notes |
| --- | --- | --- |
| API Contracts | `backend/app/schemas.py` | Pydantic models for patients, sensors, overrides, recommendations, and environment scenes. |
| Persistence | `backend/app/services/state.py` | Prisma-backed repository with memory fallback, ensuring the prototype runs even before a DB is provisioned. |
| Control Loop | `backend/app/services/control.py` | Applies rules, calls LangChain + Google Agent client, records recommendations. Runs every `BEAT_SUITE_CONTROL_INTERVAL_SECONDS` (default 45s). |
| Routes | `backend/app/api/routes.py` | Sensor and nurse endpoints accept smartwatch + clinical inputs, returning control-loop outcomes in real time. |
| Frontend data | `frontend/src/hooks/useBeatSuiteState.ts` | Bootstraps a demo patient, streams synthetic smartwatch packets, and polls `/api/patients/:mrn/state`. |
| Story sections | `frontend/src/sections/*` | Hero, PatientRoomScene (patient perspective), How It Works, Clinical Panel, Safety & Privacy, Data Stories, Footer, plus LiveCommandCenter/AdaptiveControlCenter used only on the Command Center route. |
| Routing | `frontend/src/App.tsx`, `src/pages/*` | `/` serves the public storytelling + patient view (`Landing`), `/command` exposes the clinician console (`CommandCenter`) with streaming telemetry and control forms. |

## Local development tips

1. **Backend**
   - `cd backend && pip install -e .`
   - `prisma generate && prisma migrate deploy` after installing the Prisma CLI (https://prisma-client-py.readthedocs.io/). By default, the service still operates in memory until you run migrations.
   - `uvicorn app.main:app --reload`
2. **Frontend**
   - `cd frontend && npm install`
   - `npm run dev` (proxied API calls go to `http://localhost:8000`)

## Hardware + future expansion

- The `SensorPayload` contract matches fields from a Google Smart Watch or Google Health Connect stream. Hooking up the watch simply requires posting those packets into `/api/sensors`.
- Lighting and music endpoints currently log to SQLite. Replace `repository.log_scene` with calls into the Adjust Light & Heat Controller SDK to control actual fixtures.
