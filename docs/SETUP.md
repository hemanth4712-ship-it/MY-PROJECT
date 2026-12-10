# RESQ AI — Installation, Database & Testing Guide

## 1. Environment Variables

Copy `.env.example` to `.env` in the project root:

```bash
cp .env.example .env
```

- `DATABASE_URL`: Set to your PostgreSQL connection string (`postgresql+psycopg://resq:resq_secret@localhost:5432/resq_ai`), or omit/use SQLite (`sqlite:///./resq_ai.db`) for standalone local development.
- `JWT_SECRET_KEY`: Use a strong random 64-character secret in production.
- `GEMINI_API_KEY`: Optional Google Gemini API key for **RESQ Command AI** LLM synthesis (if omitted, the deterministic verified-DB tool engine answers queries accurately with zero hallucination).
- `OPENWEATHER_API_KEY`: Optional OpenWeatherMap key for live meteorological retrieval.

---

## 2. Database Setup (PostgreSQL + Alembic)

1. Create PostgreSQL database and user:
   ```sql
   CREATE USER resq WITH PASSWORD 'resq_secret';
   CREATE DATABASE resq_ai OWNER resq;
   ```
2. Apply Alembic migrations from `backend/`:
   ```bash
   cd backend
   alembic upgrade head
   ```
   *(The FastAPI lifespan also runs `Base.metadata.create_all` and idempotently seeds roles, default users, 4 regional warehouses, 24 inventory items, 8 vehicles, 3 emergencies, and 2 road closures on initial startup.)*

---

## 3. Running Backend Locally

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Swagger API docs will be available at `http://localhost:8000/docs`.

---

## 4. Running Frontend Locally

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and proxies `/api` to `http://localhost:8000`.

---

## 5. Testing Instructions

### Backend Integration Suite (Pytest)
```bash
cd backend
.\.venv\Scripts\python.exe -m pytest tests -v
```

### Frontend TypeScript Build & Component Tests (Vitest)
```bash
cd frontend
npm run build
npm run test
```
