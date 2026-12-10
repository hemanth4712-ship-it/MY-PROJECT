# RESQ AI — Autonomous Emergency Response & Intelligent Supply Chain Swarm

> **"One Network. Multiple AI Agents. Faster Relief."**

RESQ AI is a full-stack, decision-support and disaster simulation platform built with **React + TypeScript + Vite + Tailwind CSS + Leaflet + Recharts** on the frontend and **Python FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL + Google Gemini** on the backend.

---

## Key Features

- **7-Agent Multi-Agent Swarm**:
  1. **Weather Intelligence** — Analyzes rainfall, wind gusts, and emits weather threshold alerts.
  2. **Emergency Analyst** — Evaluates affected population, disaster category, and recommends priority with rationale.
  3. **Resource Intelligence** — Inspects warehouse stock and prevents over-allocation beyond verified inventory.
  4. **Fleet Intelligence** — Validates vehicle capacity, selects optimal units, and tracks movement.
  5. **Route Intelligence** — Integrates OpenStreetMap/OSRM or road-corridor detouring around active road closures.
  6. **Logistics Coordinator** — Synthesizes complete delivery proposals.
  7. **Central Orchestrator** — Resolves conflicts, reserves stock transactionally, and submits proposals for **mandatory human approval**.
- **Human-in-the-Loop Safety Gate**: AI never dispatches real-world vehicles or allocates unapproved orders. Authorized `admin` or `coordinator` approval is required before any dispatch executes.
- **Interactive Disaster Simulation Engine**: Scenarios **A (Flood Emergency)**, **B (Earthquake Relief)**, and **C (Cyclone Emergency)** with Start, Pause, Resume, Step Execution, Reset, live logs, and Operation Summary Reports.
- **RESQ Command AI**: Conversational assistant grounded strictly in real database tool queries (with optional Google Gemini synthesis).
- **11-Module Command Center + Public Landing Page**: Overview, Emergency Operations (+ Profile), AI Agent Network, Resource Management, Warehouses, Fleet Management, Route Intelligence (Leaflet), Live Simulation, Analytics (PDF & CSV export), Notifications, and Settings (RBAC + Audit Logs).

---

## Quick Start (Docker Compose — PostgreSQL + Backend + Frontend)

```bash
cp .env.example .env
docker compose up --build
```

- Frontend UI: `http://localhost:3000`
- Backend API & Swagger Docs: `http://localhost:8000/docs`

---

## Local Development Setup

See [docs/SETUP.md](docs/SETUP.md) for full PostgreSQL, Alembic, backend, frontend, and test instructions.

### Default Demo Accounts

| Role | Email | Password | Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@resq.ai` | `ResqAdmin!2026` | Full command, RBAC user management, approvals, audit logs |
| **Coordinator** | `operator@resq.ai` | `ResqOps!2026` | CRUD operations, AI orchestration, approvals, simulation |
| **Viewer** | `viewer@resq.ai` | `ResqView!2026` | Read-only monitoring, maps, analytics, Command AI |

---

## Documentation Index

- [System Architecture & ER Design](docs/ARCHITECTURE.md)
- [Setup, Database & Testing Guide](docs/SETUP.md)
- [Backend API Reference](docs/API_REFERENCE.md)
- [14-Phase Development Checklist](docs/DEVELOPMENT_CHECKLIST.md)
