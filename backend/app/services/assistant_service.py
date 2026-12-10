import json
from typing import Any

from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.models import (
    AgentExecution,
    DeliveryOrder,
    EmergencyRequest,
    InventoryItem,
    Vehicle,
    Warehouse,
)
from app.services.analytics_service import get_overview_kpis


def _tool_high_priority_emergencies(db: Session) -> list[dict[str, Any]]:
    rows = (
        db.query(EmergencyRequest)
        .filter(EmergencyRequest.status != "resolved")
        .order_by(EmergencyRequest.affected_people.desc())
        .all()
    )
    priority_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    rows.sort(key=lambda r: (priority_rank.get(r.priority, 4), -r.affected_people))
    return [
        {
            "code": r.request_code,
            "title": r.title,
            "priority": r.priority,
            "status": r.status,
            "location": r.location_name,
            "affected_people": r.affected_people,
            "water_required": r.water_required,
            "food_required": r.food_required,
            "medicine_required": r.medicine_required,
        }
        for r in rows[:6]
    ]


def _tool_warehouses_with_supply(db: Session, category: str) -> list[dict[str, Any]]:
    items = (
        db.query(InventoryItem)
        .options(joinedload(InventoryItem.warehouse))
        .filter(InventoryItem.category == category)
        .all()
    )
    return [
        {
            "warehouse_code": it.warehouse.code,
            "warehouse_name": it.warehouse.name,
            "operational_status": it.warehouse.operational_status,
            "available_quantity": it.available_quantity,
            "unit": it.unit,
        }
        for it in sorted(items, key=lambda x: x.available_quantity, reverse=True)
        if it.available_quantity > 0
    ]


def _tool_low_stock(db: Session) -> list[dict[str, Any]]:
    items = db.query(InventoryItem).options(joinedload(InventoryItem.warehouse)).all()
    return [
        {
            "warehouse": it.warehouse.name,
            "category": it.category,
            "item_name": it.item_name,
            "available": it.available_quantity,
            "threshold": it.reorder_threshold,
        }
        for it in items
        if it.is_low_stock
    ]


def _tool_available_vehicles(db: Session) -> list[dict[str, Any]]:
    vehicles = db.query(Vehicle).filter(Vehicle.availability_status == "available").all()
    return [
        {
            "code": v.vehicle_code,
            "name": v.name,
            "type": v.vehicle_type,
            "capacity_units": v.capacity_units,
            "location": v.current_location,
        }
        for v in vehicles
    ]


def _tool_pending_deliveries(db: Session) -> list[dict[str, Any]]:
    orders = (
        db.query(DeliveryOrder)
        .filter(DeliveryOrder.status.in_(["pending_approval", "approved", "in_transit"]))
        .order_by(DeliveryOrder.id.desc())
        .all()
    )
    return [
        {
            "order_code": o.order_code,
            "emergency_request_id": o.emergency_request_id,
            "status": o.status,
            "distance_km": o.distance_km,
            "progress_percent": o.progress_percent,
            "is_simulated": o.is_simulated,
        }
        for o in orders
    ]


def _tool_latest_agent_decisions(db: Session) -> list[dict[str, Any]]:
    executions = (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .order_by(AgentExecution.id.desc())
        .limit(3)
        .all()
    )
    return [
        {
            "execution_uuid": ex.execution_uuid,
            "status": ex.status,
            "summary": ex.summary,
            "steps": [
                {"agent": m.sender_agent, "status": m.status, "rationale": m.rationale}
                for m in ex.messages
            ],
        }
        for ex in executions
    ]


def ask_resq_command_ai(db: Session, message: str, history: list[dict[str, str]]) -> dict[str, Any]:
    """Query live database tools and optionally synthesize via Gemini API."""
    q = message.lower()
    used_tools: list[str] = []
    citations: dict[str, Any] = {}

    if any(k in q for k in ["priority", "emergency", "critical", "urgent", "request"]):
        used_tools.append("get_high_priority_emergencies")
        citations["high_priority_emergencies"] = _tool_high_priority_emergencies(db)

    if any(k in q for k in ["water", "food", "medicine", "blanket", "hygiene", "first aid", "warehouse"]):
        cat = "drinking_water"
        if "food" in q:
            cat = "food_packages"
        elif "medicine" in q:
            cat = "medicines"
        elif "blanket" in q:
            cat = "blankets"
        elif "hygiene" in q:
            cat = "hygiene_kits"
        elif "first aid" in q:
            cat = "first_aid_kits"
        used_tools.append(f"find_warehouses_with_supply({cat})")
        citations[f"warehouses_{cat}"] = _tool_warehouses_with_supply(db, cat)

    if any(k in q for k in ["low", "shortage", "running out", "stock"]):
        used_tools.append("get_low_stock_supplies")
        citations["low_stock_supplies"] = _tool_low_stock(db)

    if any(k in q for k in ["vehicle", "fleet", "truck", "available"]):
        used_tools.append("get_available_vehicles")
        citations["available_vehicles"] = _tool_available_vehicles(db)

    if any(k in q for k in ["pending", "delivery", "deliveries", "dispatch", "approval"]):
        used_tools.append("get_pending_deliveries")
        citations["pending_deliveries"] = _tool_pending_deliveries(db)

    if any(k in q for k in ["agent", "decision", "orchestrator", "explain", "why"]):
        used_tools.append("get_latest_agent_decisions")
        citations["latest_agent_decisions"] = _tool_latest_agent_decisions(db)

    if not used_tools or any(k in q for k in ["summary", "overview", "status", "report"]):
        used_tools.append("get_operation_summary")
        citations["operation_kpis"] = get_overview_kpis(db)
        if "high_priority_emergencies" not in citations:
            citations["high_priority_emergencies"] = _tool_high_priority_emergencies(db)

    settings = get_settings()
    if settings.gemini_api_key:
        try:
            from google import genai

            client = genai.Client(api_key=settings.gemini_api_key)
            prompt = (
                "You are RESQ COMMAND AI, an emergency operations assistant. "
                "Answer ONLY using the verified database JSON below. Never invent numbers, warehouses, vehicles, or IDs. "
                "If a list is empty, state that clearly. Keep the answer concise, structured, and operational.\n\n"
                f"User Question: {message}\n\n"
                f"Verified Database Context:\n{json.dumps(citations, indent=2)}"
            )
            response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
            if response and response.text:
                return {
                    "reply": response.text.strip(),
                    "used_tools": used_tools,
                    "provider": f"Gemini ({settings.gemini_model}) + Verified DB Tools",
                    "data_citations": citations,
                }
        except Exception:
            pass

    # Grounded deterministic response when Gemini API key is not configured or unavailable
    lines = ["**RESQ COMMAND AI — Verified Operational Readout**"]
    if "operation_kpis" in citations:
        k = citations["operation_kpis"]
        lines.append(
            f"- **Operations Snapshot**: {k['total_emergencies']} emergencies ({k['critical_emergencies']} critical), "
            f"{k['pending_approvals']} pending approvals, {k['active_deliveries']} active deliveries, "
            f"{k['available_vehicles']} available vehicles, {k['total_available_supplies']} total supply units across {k['available_warehouses']} operational warehouses."
        )
    if "high_priority_emergencies" in citations:
        ems = citations["high_priority_emergencies"]
        if ems:
            lines.append("- **Highest-Priority Emergencies**:")
            for e in ems[:4]:
                lines.append(
                    f"  - `{e['code']}` ({e['priority'].upper()} / {e['status']}): {e['title']} at {e['location']} — {e['affected_people']} affected"
                )
        else:
            lines.append("- No unresolved emergency requests found.")
    for key, val in citations.items():
        if key.startswith("warehouses_"):
            cat_label = key.replace("warehouses_", "").replace("_", " ")
            if val:
                lines.append(f"- **Warehouses with {cat_label}**:")
                for w in val:
                    lines.append(f"  - `{w['warehouse_code']}` {w['warehouse_name']}: {w['available_quantity']} {w['unit']} available")
            else:
                lines.append(f"- No warehouses currently hold available {cat_label}.")
    if "low_stock_supplies" in citations:
        low = citations["low_stock_supplies"]
        if low:
            lines.append("- **Low-Stock Alerts**:")
            for l in low:
                lines.append(f"  - {l['warehouse']} · {l['item_name']}: {l['available']} left (threshold {l['threshold']})")
        else:
            lines.append("- **Low-Stock Alerts**: None — all inventory items are above reorder thresholds.")
    if "available_vehicles" in citations:
        vehs = citations["available_vehicles"]
        lines.append(f"- **Available Fleet ({len(vehs)} units)**: " + (", ".join(f"{v['code']} ({v['type']}, cap {v['capacity_units']})" for v in vehs[:6]) or "None"))
    if "pending_deliveries" in citations:
        dels = citations["pending_deliveries"]
        if dels:
            lines.append("- **Pending & Active Deliveries**:")
            for d in dels:
                lines.append(f"  - `{d['order_code']}` [{d['status']}] — {d['distance_km']} km ({d['progress_percent']}% complete)")
        else:
            lines.append("- **Pending & Active Deliveries**: None currently queued.")
    if "latest_agent_decisions" in citations:
        decs = citations["latest_agent_decisions"]
        if decs:
            latest = decs[0]
            lines.append(f"- **Latest Agent Execution (`{latest['execution_uuid']}`, {latest['status']})**: {latest['summary']}")
            for st in latest["steps"]:
                lines.append(f"  - *{st['agent']}*: {st['rationale']}")
        else:
            lines.append("- No agent orchestration executions recorded yet.")

    return {
        "reply": "\n".join(lines),
        "used_tools": used_tools,
        "provider": "Deterministic Verified DB Engine",
        "data_citations": citations,
    }
