# RESQ AI — Backend API v1 Reference

Base URL: `/api/v1` (Interactive OpenAPI docs at `/docs`)

## Authentication & RBAC
- `POST /auth/login` — Exchange email & password for JWT Bearer token.
- `POST /auth/register` — Register a `viewer` account.
- `GET /auth/me` — Current authenticated user profile.
- `GET /auth/users` *(admin)* — List all users.
- `PATCH /auth/users/{id}/role` *(admin)* — Update user role or activation status.

## Emergency Operations
- `GET /emergencies` — List/search/filter emergency requests (`search`, `status`, `priority`, `category`).
- `POST /emergencies` *(admin, coordinator)* — Create emergency request.
- `GET /emergencies/{id}` — Retrieve emergency profile.
- `PATCH /emergencies/{id}` *(admin, coordinator)* — Update emergency fields/status.
- `DELETE /emergencies/{id}` *(admin, coordinator)* — Delete emergency request.
- `POST /emergencies/{id}/analyze` *(admin, coordinator)* — Execute the 7-agent orchestrator on an emergency.
- `GET /emergencies/{id}/deliveries` — List delivery orders linked to an emergency.

## Warehouses & Inventory
- `GET /warehouses`, `POST /warehouses`, `GET /warehouses/{id}`, `PATCH /warehouses/{id}`, `DELETE /warehouses/{id}`
- `GET /warehouses/{id}/inventory` — Per-warehouse stock breakdown.
- `GET /inventory` — Filterable inventory across all 6 supply categories.
- `POST /inventory/{id}/adjust` *(admin, coordinator)* — Transactional `restock`, `adjustment`, or `release`.
- `POST /inventory/allocate` *(admin, coordinator)* — Atomic stock reservation with over-allocation protection.
- `GET /inventory/transactions` — Audit ledger of inventory mutations.

## Fleet & Deliveries (Human Approval Gate)
- `GET /vehicles`, `POST /vehicles`, `PATCH /vehicles/{id}`, `DELETE /vehicles/{id}`, `GET /vehicles/{id}/history`
- `GET /deliveries`, `GET /deliveries/{id}`
- `POST /deliveries/{id}/approve` *(admin, coordinator)* — Approve AI proposal, deduct reserved stock, dispatch vehicle.
- `POST /deliveries/{id}/reject` *(admin, coordinator)* — Reject proposal & release reserved stock.
- `POST /deliveries/{id}/advance` *(admin, coordinator)* — Advance transit telemetry to delivery completion.

## AI Agents, Routes & Simulation
- `GET /agents/executions`, `GET /agents/executions/{id}`, `POST /agents/orchestrate/{emergency_id}`, `POST /agents/executions/{id}/retry`, `POST /agents/weather/check`
- `POST /routes/recommend` — Compute closure-aware route with provenance and safety disclaimer.
- `GET /routes/closures`, `POST /routes/closures`, `PATCH /routes/closures/{id}/toggle`, `DELETE /routes/closures/{id}`
- `GET /simulation/scenarios`, `GET /simulation/current`, `GET /simulation/sessions`, `POST /simulation/start`, `POST /simulation/{id}/pause`, `POST /simulation/{id}/resume`, `POST /simulation/{id}/step`, `POST /simulation/{id}/reset`, `GET /simulation/{id}/report`

## RESQ Command AI, Analytics & Governance
- `POST /assistant/chat` — Grounded conversational operations assistant.
- `GET /analytics/overview`, `GET /analytics/charts`, `GET /analytics/export/csv`, `GET /analytics/export/pdf`
- `GET /notifications`, `PATCH /notifications/{id}/read`, `POST /notifications/read-all`
- `GET /settings/system`, `GET /settings/audit-logs`
