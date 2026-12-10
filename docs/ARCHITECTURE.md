# RESQ AI — System Architecture & Engineering Blueprint

> **"One Network. Multiple AI Agents. Faster Relief."**  
> Autonomous Emergency Response & Intelligent Supply Chain Swarm

---

## 1. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend (React + TypeScript + Vite)"]
        LP["Public Landing Page\n(Animated Network + Capabilities)"]
        AUTH["Auth Portal\n(JWT Login / RBAC)"]
        APP["Command Center Shell\n(11 Operational Modules)"]
        MAP["Route Intelligence Map\n(Leaflet + OpenStreetMap)"]
        SIM["Live Simulation Console\n(Scenarios A / B / C)"]
        CHAT["RESQ Command AI Drawer\n(Conversational Tool-Use Assistant)"]
    end

    subgraph API["Backend API Layer (FastAPI + Pydantic v2)"]
        GW["API Router (/api/v1)\nRate Limiter + RBAC + Audit Middleware"]
        CRUD["Domain Services\nEmergencies · Warehouses · Inventory · Fleet · Analytics"]
        ORCH["Central Agent Orchestration Service\nExecution IDs · Retries · Logs · Human Approval Gate"]
        SIMENG["Disaster Simulation Engine\nState Machine · Tick Loop · Scenario Loader"]
        AIHELP["RESQ Command AI Service\nGemini API + Read-Only DB Tool Calls"]
    end

    subgraph Agents["Seven Specialized AI Agents"]
        A1["1. Weather Intelligence"]
        A2["2. Emergency Analyst"]
        A3["3. Resource Intelligence"]
        A4["4. Fleet Intelligence"]
        A5["5. Route Intelligence"]
        A6["6. Logistics Coordinator"]
        A7["7. Central Orchestrator"]
    end

    subgraph Data["Data & External Integrations"]
        PG[("PostgreSQL 16\nSQLAlchemy + Alembic\nTransactional Inventory Locks")]
        GEMINI["Google Gemini API\n(Structured JSON + Tool Calling)"]
        EXT["External Feeds (Optional / Configurable)\nOpenWeather / OSRM / OpenStreetMap"]
    end

    Client -->|HTTPS / REST + WebSocket/SSE| GW
    GW --> CRUD
    GW --> ORCH
    GW --> SIMENG
    GW --> AIHELP

    ORCH --> A1 & A2 & A3 & A4 & A5 & A6
    A1 & A2 & A3 & A4 & A5 & A6 --> A7
    A7 -->|Proposal -> Pending Human Approval| ORCH
    SIMENG --> ORCH
    SIMENG --> CRUD

    CRUD --> PG
    ORCH --> PG
    SIMENG --> PG
    AIHELP --> PG
    AIHELP --> GEMINI
    Agents -->|Optional LLM Enrichment| GEMINI
    A1 & A5 -.->|Configured Feeds / Fallback| EXT
```

---

## 2. Complete Project Folder Structure

```text
MY PROJECT/
├── .env.example                          # Environment template (DB, JWT, Gemini, Weather/OSRM)
├── docker-compose.yml                    # PostgreSQL 16 + FastAPI Backend + Frontend Nginx/Vite
├── README.md                             # Project overview, setup, and usage guide
├── docs/
│   ├── ARCHITECTURE.md                   # System architecture, ER design, API & agent specs
│   ├── DEVELOPMENT_CHECKLIST.md          # 14-phase execution checklist & verification log
│   ├── API_REFERENCE.md                  # Endpoint contracts & auth roles
│   └── SETUP.md                          # Database, backend, frontend, and test instructions
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                       # FastAPI app factory, CORS, rate-limit, lifespan
│   │   ├── core/
│   │   │   ├── config.py                 # Pydantic Settings (.env loading)
│   │   │   ├── database.py               # SQLAlchemy engine, SessionLocal, Base
│   │   │   ├── security.py               # Password hashing (bcrypt/pbkdf2), JWT tokens, RBAC
│   │   │   ├── rate_limit.py             # Sliding-window in-memory rate limiter
│   │   │   └── audit.py                  # Audit log writer helper
│   │   ├── models/                       # SQLAlchemy ORM models (15+ tables)
│   │   │   ├── __init__.py
│   │   │   ├── user.py                   # users, roles
│   │   │   ├── emergency.py              # disaster_events, emergency_requests
│   │   │   ├── inventory.py              # warehouses, inventory_items, inventory_transactions
│   │   │   ├── logistics.py              # vehicles, delivery_orders, delivery_items
│   │   │   ├── agent.py                  # agent_executions, agent_messages
│   │   │   └── system.py                 # notifications, audit_logs, simulation_sessions
│   │   ├── schemas/                      # Pydantic request/response contracts
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── router.py             # Aggregated v1 API router
│   │   │       ├── health.py
│   │   │       ├── auth.py
│   │   │       ├── emergencies.py
│   │   │       ├── warehouses.py
│   │   │       ├── inventory.py
│   │   │       ├── vehicles.py
│   │   │       ├── deliveries.py
│   │   │       ├── agents.py
│   │   │       ├── routes.py
│   │   │       ├── simulation.py
│   │   │       ├── assistant.py
│   │   │       ├── analytics.py
│   │   │       ├── notifications.py
│   │   │       └── settings.py
│   │   ├── services/
│   │   │   ├── inventory_service.py      # Transactional stock reserve/release/deduct
│   │   │   ├── delivery_service.py       # Approval gate & dispatch lifecycle
│   │   │   ├── route_service.py          # OSRM / Haversine + road closure avoidance
│   │   │   ├── weather_service.py        # OpenWeather / configured scenario weather
│   │   │   ├── analytics_service.py      # Aggregations, CSV & PDF (ReportLab) exports
│   │   │   └── assistant_service.py      # RESQ Command AI (Gemini + real DB tool-calling)
│   │   ├── agents/
│   │   │   ├── base.py                   # BaseAgent, AgentMessage, AgentContext, retry logic
│   │   │   ├── weather_agent.py          # Agent 1: Weather Intelligence
│   │   │   ├── emergency_agent.py        # Agent 2: Emergency Analyst
│   │   │   ├── resource_agent.py         # Agent 3: Resource Intelligence
│   │   │   ├── fleet_agent.py            # Agent 4: Fleet Intelligence
│   │   │   ├── route_agent.py            # Agent 5: Route Intelligence
│   │   │   ├── logistics_agent.py        # Agent 6: Logistics Coordinator
│   │   │   └── orchestrator.py           # Agent 7: Central Orchestrator + Pipeline
│   │   ├── simulation/
│   │   │   ├── scenarios.py              # Scenarios A (Flood), B (Earthquake), C (Cyclone)
│   │   │   └── engine.py                 # Stateful simulation lifecycle & tick progression
│   │   └── seed.py                       # Deterministic initial seed data (roles, admin, sample nodes)
│   └── tests/
│       ├── conftest.py
│       ├── test_health_auth.py
│       ├── test_emergencies.py
│       ├── test_inventory_transactions.py
│       ├── test_vehicles.py
│       ├── test_agents_orchestrator.py
│       ├── test_simulation_engine.py
│       └── test_analytics_assistant.py
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── index.css                     # Dark navy/black theme, glassmorphism tokens
        ├── types/                        # TypeScript interfaces mirroring Pydantic schemas
        ├── api/                          # Typed API client with JWT interceptor
        ├── context/                      # AuthContext, NotificationContext, CommandAIContext
        ├── components/
        │   ├── layout/                   # AppShell, Sidebar (11 nav items), Topbar
        │   ├── landing/                  # Hero, AnimatedNetworkCanvas, AgentShowcase, Preview
        │   ├── common/                   # GlassCard, StatusBadge, Modal, EmptyState, DataProvenanceBadge
        │   ├── map/                      # Leaflet DisasterMap, RoutePolyline, LayerControls
        │   ├── agents/                   # AnimatedAgentGraph, ExecutionTraceModal
        │   └── assistant/                # ResqCommandAIDrawer
        └── pages/
            ├── LandingPage.tsx
            ├── LoginPage.tsx
            ├── OverviewPage.tsx          # 1. Overview
            ├── EmergenciesPage.tsx       # 2. Emergency Operations (+ EmergencyDetailPage)
            ├── EmergencyDetailPage.tsx
            ├── AgentNetworkPage.tsx      # 3. AI Agent Network
            ├── ResourcesPage.tsx         # 4. Resource Management
            ├── WarehousesPage.tsx        # 5. Warehouses
            ├── FleetPage.tsx             # 6. Fleet Management
            ├── RouteIntelligencePage.tsx # 7. Route Intelligence
            ├── SimulationPage.tsx        # 8. Live Simulation
            ├── AnalyticsPage.tsx         # 9. Analytics
            ├── NotificationsPage.tsx     # 10. Notifications
            └── SettingsPage.tsx          # 11. Settings
```

---

## 3. Database Relationship Design (PostgreSQL)

```mermaid
erDiagram
    roles ||--o{ users : "assigned_to"
    users ||--o{ emergency_requests : "created_by"
    users ||--o{ audit_logs : "actor"
    users ||--o{ notifications : "recipient"

    disaster_events ||--o{ emergency_requests : "triggers"
    disaster_events ||--o{ simulation_sessions : "simulates"

    warehouses ||--o{ inventory_items : "stores"
    warehouses ||--o{ vehicles : "bases"
    warehouses ||--o{ delivery_orders : "dispatches_from"

    inventory_items ||--o{ inventory_transactions : "tracks"
    emergency_requests ||--o{ delivery_orders : "fulfilled_by"
    emergency_requests ||--o{ agent_executions : "analyzed_in"

    vehicles ||--o{ delivery_orders : "assigned_to"
    delivery_orders ||--o{ delivery_items : "contains"
    inventory_items ||--o{ delivery_items : "allocates"

    agent_executions ||--o{ agent_messages : "emits"
    simulation_sessions ||--o{ agent_executions : "runs"
```

### Key Relational Constraints & Integrity Rules
- **15 Core Tables**: `roles`, `users`, `disaster_events`, `emergency_requests`, `warehouses`, `inventory_items`, `inventory_transactions`, `vehicles`, `delivery_orders`, `delivery_items`, `agent_executions`, `agent_messages`, `notifications`, `audit_logs`, `simulation_sessions`.
- **Transactional Stock Safety**: `inventory_items` maintains `stock_quantity`, `reserved_quantity`, and computed `available_quantity` (`stock_quantity - reserved_quantity`), guarded by `SELECT ... FOR UPDATE` row locks (or atomic conditional updates) inside DB transactions so reservations can never exceed available stock.
- **Human-in-the-Loop Gate**: `delivery_orders` created by the Logistics Coordinator / Central Orchestrator enter `pending_approval` status. Stock is reserved only upon creation/validation and dispatched only when an authorized `admin` or `coordinator` explicitly approves the plan.

---

## 4. Frontend Page Breakdown

1. **Public Landing Page (`/`)**: Hero with animated disaster supply-network SVG/Canvas, problem/vision introduction, 7-agent swarm architecture showcase, key capabilities, step-by-step workflow, interactive dashboard preview, CTA buttons (`Launch Command Center`, `Run Live Simulation`).
2. **Auth Portal (`/login`)**: JWT login + demo operator/admin credentials notice + role-aware redirect.
3. **Command Center (`/app/...`) — 11 Dedicated Pages**:
   1. **Overview (`/app/overview`)**: 8 live KPI cards (Total Emergencies, Critical, Pending Approvals, Active Deliveries, Available Warehouses, Total Supplies, Available Vehicles, Completed Deliveries), trends & distribution charts, AI activity feed, alerts.
   2. **Emergency Operations (`/app/emergencies` & `/app/emergencies/:id`)**: Search/filter/create/edit/delete emergencies, trigger AI Orchestration pipeline, detailed emergency profile with AI reasoning and delivery history.
   3. **AI Agent Network (`/app/agents`)**: Animated 7-node agent communication graph showing live/latest execution flows, structured JSON message inspector, retry controls, execution logs.
   4. **Resource Management (`/app/resources`)**: Supply catalog across 6 categories (`food_packages`, `drinking_water`, `medicines`, `first_aid_kits`, `blankets`, `hygiene_kits`), stock/reserved/available meters, low-stock alerts, restock & transaction ledger.
   5. **Warehouses (`/app/warehouses`)**: Warehouse CRUD, capacity utilization, contact details, per-warehouse inventory breakdown, interactive map markers.
   6. **Fleet Management (`/app/fleet`)**: Vehicle CRUD, capacity validation, warehouse assignment, active delivery tracking, movement/status history.
   7. **Route Intelligence (`/app/routes`)**: Interactive Leaflet + OpenStreetMap view with layered markers (emergencies, warehouses, vehicles), road closure toggles, route polylines, and explicit data-provenance badges (`Verified DB`, `External Feed`, `Simulated`) + safety disclaimer.
   8. **Live Simulation (`/app/simulation`)**: Scenario A (Flood), B (Earthquake), C (Cyclone) controls (Start, Pause, Resume, Reset), step-by-step pipeline timeline, human approval modal for generated delivery proposals, real-time agent logs, operation summary report.
   9. **Analytics (`/app/analytics`)**: Recharts visualizations (emergency trends, resource utilization, supply allocation, delivery completion, vehicle availability, agent performance) + PDF and CSV report downloads.
   10. **Notifications (`/app/notifications`)**: Filterable operational alerts, low-stock warnings, weather threshold alerts, pending approval prompts, mark-read actions.
   11. **Settings (`/app/settings`)**: User profile & role management (Admin), weather/route feed configuration status, Gemini AI status, audit log viewer.

---

## 5. Backend API Breakdown (`/api/v1`)

| Module | Prefix | Key Endpoints |
| :--- | :--- | :--- |
| Health | `/health` | `GET /health` |
| Auth & Users | `/auth` | `POST /login`, `POST /register`, `GET /me`, `GET /users`, `PATCH /users/{id}/role` |
| Emergencies | `/emergencies` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}`, `POST /{id}/analyze` |
| Warehouses | `/warehouses` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}` |
| Inventory | `/inventory` | `GET /`, `POST /`, `POST /{id}/adjust`, `POST /allocate`, `GET /transactions` |
| Vehicles | `/vehicles` | `GET /`, `POST /`, `PATCH /{id}`, `DELETE /{id}`, `GET /{id}/history` |
| Deliveries | `/deliveries` | `GET /`, `POST /{id}/approve`, `POST /{id}/reject`, `POST /{id}/advance`, `GET /{id}` |
| Agents | `/agents` | `GET /executions`, `GET /executions/{id}`, `POST /orchestrate/{emergency_id}`, `POST /weather/check`, `POST /executions/{id}/retry` |
| Routes | `/routes` | `POST /recommend`, `GET /closures`, `POST /closures`, `DELETE /closures/{id}` |
| Simulation | `/simulation` | `GET /scenarios`, `GET /current`, `POST /start`, `POST /{id}/pause`, `POST /{id}/resume`, `POST /{id}/reset`, `POST /{id}/step`, `GET /{id}/report` |
| Assistant | `/assistant` | `POST /chat` (RESQ Command AI backed by Gemini + verified DB tool calls) |
| Analytics | `/analytics` | `GET /overview`, `GET /charts`, `GET /export/csv`, `GET /export/pdf` |
| Notifications & Audit | `/notifications`, `/settings` | `GET /notifications`, `PATCH /notifications/{id}/read`, `GET /settings/audit-logs`, `GET /settings/system` |

---

## 6. AI Agent Communication Architecture

```mermaid
sequenceDiagram
    participant Op as Operator / Simulation
    participant Orch as Central Orchestrator (Agent 7)
    participant Wx as Weather Intelligence (Agent 1)
    participant Em as Emergency Analyst (Agent 2)
    participant Res as Resource Intelligence (Agent 3)
    participant Flt as Fleet Intelligence (Agent 4)
    participant Rte as Route Intelligence (Agent 5)
    participant Log as Logistics Coordinator (Agent 6)
    participant DB as PostgreSQL

    Op->>Orch: Trigger Orchestration (emergency_id)
    Orch->>DB: Create agent_execution (exec_uuid, status=running)
    Orch->>Wx: Analyze weather risk at (lat, lon)
    Wx-->>Orch: JSON {risk_level, rainfall_mm, alerts}
    Orch->>Em: Analyze emergency & population impact
    Em-->>Orch: JSON {priority, required_supplies, rationale}
    Orch->>Res: Check warehouse stock & reserve candidates
    Res-->>Orch: JSON {allocations, shortages, warehouse_id}
    Orch->>Flt: Match available vehicle by capacity
    Flt-->>Orch: JSON {vehicle_id, capacity_ok, eta_min}
    Orch->>Rte: Compute route avoiding road closures
    Rte-->>Orch: JSON {waypoints, distance_km, provenance, warning}
    Orch->>Log: Synthesize delivery proposal
    Log-->>Orch: JSON {delivery_order_draft, completeness}
    Orch->>Orch: Validate schemas, resolve conflicts, build unified plan
    Orch->>DB: Save agent_messages + pending_approval delivery_order
    Orch-->>Op: Return unified response plan awaiting Human Approval
```

### Reliability & Governance Controls
- Every agent message uses a typed `AgentEnvelope` (`execution_id`, `message_id`, `sender`, `recipient`, `step_index`, `status`, `payload`, `confidence`, `error`, `timestamp`).
- Up to 2 automatic retries on transient agent/tool errors, logged in `agent_messages`.
- **Strict Grounding & Human Control**: Agents never invent stock or vehicles—Resource and Fleet agents query live PostgreSQL tables directly; the Orchestrator creates a `pending_approval` proposal that cannot dispatch until a human operator/admin clicks **Approve**.
