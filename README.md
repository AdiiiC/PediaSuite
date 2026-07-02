# PediaSuite 🏥

A **unified pediatric clinical decision-support platform**. One screen for the child: open a patient record, run smart diagnostic tools (imaging, signals, vitals), and get a single AI-generated, explainable summary.

> ⚠️ **Decision support only.** PediaSuite is a research/portfolio demo. It is **not** a certified medical device, is **not** for real clinical use, and uses only synthetic / public de-identified data. The clinician always makes the final call.

---

## Architecture (for clinicians)

```mermaid
flowchart TB
    DOCTOR([👩‍⚕️ Doctor logs in])
    subgraph PLATFORM["🏥 PediaSuite — One Screen for the Child"]
        PATIENT[["👶 Open the child's record"]]
        subgraph TOOLS["Smart Tools"]
            T1[🦴 Bone Age]
            T2[🫁 Pneumonia]
            T5[⚠️ Sepsis Early Warning]
        end
        ASSISTANT{{"🤖 AI Assistant — combines results"}}
        REPORT[/"📋 Clear report + why + next steps"/]
    end
    DOCTOR --> PATIENT --> TOOLS --> ASSISTANT --> REPORT --> DOCTOR
```

## Tech stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, CSS design system, React Router, TanStack Query |
| Backend | FastAPI, Pydantic v2, OAuth2 + JWT, Argon2 password hashing, RBAC |
| Security | Rate limiting, strict CORS, security headers, input validation, audit log |
| Testing | Pytest + httpx (backend), Vitest + Testing Library (frontend) |
| Tooling | Docker, docker-compose, Ruff, ESLint |

## Repository layout

```
PediaSuite/
├── backend/            # FastAPI gateway + modules + orchestrator
│   ├── app/
│   │   ├── core/       # config, security, rbac, audit, rate limit
│   │   ├── api/        # auth, patients, modules, orchestrator routes
│   │   ├── models/     # pydantic schemas
│   │   └── services/   # in-memory stores + inference stubs
│   └── tests/          # pytest suite
└── frontend/           # React + TypeScript dashboard
    ├── src/
    │   ├── components/ # UI building blocks
    │   ├── pages/      # Login, Dashboard
    │   ├── api/        # typed API client
    │   └── styles/     # CSS design system
    └── tests/
```

## Quick start

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit SECRET_KEY
uvicorn app.main:app --reload
# API docs at http://localhost:8000/docs
```

### Frontend
```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

### Run tests
```bash
# Backend
cd backend && pytest -v --cov=app

# Frontend
cd frontend && npm test
```

### Docker
```bash
docker compose up --build
```

## Demo credentials (seeded, dev only)

| Role | Username | Password |
|------|----------|----------|
| Doctor | `dr.house` | `Diagnosis!2026` |
| Nurse  | `nurse.joy` | `CarePlan!2026` |

> Change/remove seed accounts before any non-local deployment.
