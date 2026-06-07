<<<<<<< HEAD
## StockAI Monorepo (Full-Stack)

AI-powered stock analysis platform scaffold built as a clean monorepo:

- **`frontend/`**: Next.js + TypeScript UI
- **`backend/`**: FastAPI API gateway (validates requests, calls AI)
- **`ai-service/`**: FastAPI inference microservice (PyTorch-backed)
- **`shared/`**: Shared TypeScript types/interfaces used by the frontend

### Architecture

Request flow:

1. **Browser → Frontend (Next.js)**: user submits a symbol + settings.
2. **Frontend → Backend**: `POST /api/analyze`
3. **Backend → AI Service** (internal): `POST /analyze`
4. **Backend → Frontend**: normalized response (`score`, `label`, `confidence`, `explanation`)

Service interaction diagram:

```mermaid
flowchart LR
  U[User Browser] --> F[frontend:3000]
  F -->|POST /api/analyze| B[backend:8000]
  B -->|POST /analyze| A[ai-service:8001]
```

### Repo layout

```text
.
├─ frontend/            # Next.js (App Router) + TS
├─ backend/             # FastAPI gateway
├─ ai-service/          # FastAPI + PyTorch inference
├─ shared/              # shared TS types
└─ docker-compose.yml   # run full stack locally
```

### Run with Docker (recommended)

Prereqs:
- Docker Desktop

Commands:

```bash
docker compose up --build
```

Then open:
- **Frontend**: `http://localhost:3000`
- **Backend health**: `http://localhost:8000/healthz`
- **AI service health**: `http://localhost:8001/healthz`

Background jobs (Celery):
- A **Redis** broker and **Celery worker + beat** are started by `docker compose`.
- Periodic tasks are scheduled for:
  - fetching stock data
  - updating predictions
  - computing sentiment scores

### Local development (without Docker)

Prereqs:
- Node.js 20+ (22 recommended)
- Python 3.11+

1) Frontend + shared types:

```bash
npm install
npm -w shared run build
npm -w frontend run dev
```

2) AI service:

```bash
python -m venv .venv
.venv/Scripts/pip install -r ai-service/requirements.txt
.venv/Scripts/python -m uvicorn app.main:app --app-dir ai-service --host 0.0.0.0 --port 8001
```

3) Backend:

```bash
.venv/Scripts/pip install -r backend/requirements.txt
set AI_SERVICE_URL=http://localhost:8001
.venv/Scripts/python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
```

### Environment variables

Copy examples (optional):

```bash
copy backend\.env.example backend\.env
copy ai-service\.env.example ai-service\.env
copy frontend\.env.example frontend\.env.local
```

Key variables:
- **Frontend**
  - `NEXT_PUBLIC_API_BASE_URL`: backend base URL reachable from the browser
- **Backend**
  - `AI_SERVICE_URL`: internal URL to reach `ai-service`
  - `REQUEST_TIMEOUT_S`: timeout for AI requests
  - `DATABASE_URL`: Postgres connection string (SQLAlchemy)
- **AI service**
  - `PORT`: listen port

### Database migrations (Alembic)

Set `DATABASE_URL` and run:

```bash
.venv/Scripts/pip install -r backend/requirements.txt
set DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/stockai
.venv/Scripts/python -m alembic -c backend/alembic.ini upgrade head
```

### Background jobs (Celery) without Docker

In one terminal (Redis must be running):

```bash
.venv/Scripts/pip install -r backend/requirements.txt
set CELERY_BROKER_URL=redis://localhost:6379/0
set CELERY_RESULT_BACKEND=redis://localhost:6379/1
.venv/Scripts/python -m celery -A app.core.celery_app.celery_app worker -l INFO
```

In another terminal (beat scheduler):

```bash
.venv/Scripts/python -m celery -A app.core.celery_app.celery_app beat -l INFO
```

### Production notes

- **CORS**: backend currently allows `*` for convenience; lock this down for production.
- **Next.js**: Docker image uses `output: "standalone"` for slimmer runtime.
- **Health checks**: `docker-compose.yml` includes simple HTTP health checks for dependency ordering.

=======
# AI-Stock-Analyzer
>>>>>>> 11ba320be09980b44ad1ef4042f8f38813d5e52c
