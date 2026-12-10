import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.agents.base import AgentContext
from app.agents.emergency_agent import EmergencyAnalystAgent
from app.agents.fleet_agent import FleetIntelligenceAgent
from app.agents.logistics_agent import LogisticsCoordinatorAgent
from app.agents.resource_agent import ResourceIntelligenceAgent
from app.agents.route_agent import RouteIntelligenceAgent
from app.agents.weather_agent import WeatherIntelligenceAgent
from app.core.audit import write_audit_log
from app.models.agent import AgentExecution, AgentMessage
from app.models.emergency import EmergencyRequest
from app.models.logistics import DeliveryItem, DeliveryOrder, Vehicle, VehicleHistory
from app.models.system import Notification
from app.models.user import User
from app.services.inventory_service import reserve_stock


def orchestrate_emergency_response(
    db: Session,
    *,
    emergency_id: int,
    trigger_source: str = "manual",
    simulation_session_id: Optional[int] = None,
    scenario_weather: Optional[dict[str, Any]] = None,
    actor: Optional[User] = None,
) -> AgentExecution:
    """Execute the 7-agent swarm pipeline, resolve conflicts, reserve stock, and create a human-approval delivery proposal."""
    emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    if not emergency:
        raise ValueError(f"EmergencyRequest {emergency_id} not found")

    exec_uuid = f"EXEC-{uuid.uuid4().hex[:10].upper()}"
    execution = AgentExecution(
        execution_uuid=exec_uuid,
        emergency_request_id=emergency.id,
        simulation_session_id=simulation_session_id,
        trigger_source=trigger_source,
        status="running",
        summary="Orchestration pipeline started",
        unified_plan_json={},
    )
    db.add(execution)
    db.flush()

    emergency.status = "analyzing"
    ctx = AgentContext(
        db=db,
        execution_id=execution.id,
        emergency_id=emergency.id,
        is_simulated=emergency.is_simulated or simulation_session_id is not None,
        scenario_weather=scenario_weather,
    )

    pipeline = [
        WeatherIntelligenceAgent(),
        EmergencyAnalystAgent(),
        ResourceIntelligenceAgent(),
        FleetIntelligenceAgent(),
        RouteIntelligenceAgent(),
        LogisticsCoordinatorAgent(),
    ]

    total_retries = 0
    for idx, agent in enumerate(pipeline, start=1):
        out, retries = agent.execute_with_retry(ctx)
        total_retries += retries
        db.add(
            AgentMessage(
                execution_id=execution.id,
                message_uuid=str(uuid.uuid4()),
                step_index=idx,
                sender_agent=out.sender_agent,
                recipient_agent=out.recipient_agent,
                status=out.status,
                payload_json=out.payload,
                rationale=out.rationale,
                duration_ms=out.duration_ms,
            )
        )
        if out.status == "failed":
            execution.status = "failed"
            execution.retry_count = total_retries
            execution.summary = f"Pipeline halted at {out.sender_agent}: {out.rationale}"
            execution.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(execution)
            return execution

    # Agent 7: Central Orchestrator validation, conflict resolution & unified plan
    proposal = ctx.shared_state["logistics_proposal"]
    res_plan = ctx.shared_state["resource_plan"]
    fleet_plan = ctx.shared_state["fleet_plan"]
    route_plan = ctx.shared_state["route_plan"]
    em_analysis = ctx.shared_state["emergency_analysis"]
    weather_plan = ctx.shared_state["weather"]

    allocations = list(res_plan.get("allocations", []))
    vehicle_cap = int(fleet_plan.get("capacity_units") or 0)
    conflicts_resolved: list[str] = []

    if fleet_plan.get("vehicle_id") and vehicle_cap > 0:
        total_cargo = sum(a["allocated"] for a in allocations)
        if total_cargo > vehicle_cap:
            scale = vehicle_cap / total_cargo
            for a in allocations:
                a["allocated"] = max(1, int(a["allocated"] * scale))
            conflicts_resolved.append(
                f"Scaled cargo quantities proportionally to fit vehicle capacity ({vehicle_cap} units)."
            )

    # Update emergency priority & AI rationale
    emergency.priority = em_analysis["recommended_priority"]
    emergency.ai_rationale = (
        f"[{exec_uuid}] Weather: {weather_plan['risk_level'].upper()} | "
        f"Warehouse: {res_plan['warehouse_code']} | "
        f"Vehicle: {fleet_plan.get('vehicle_code') or 'Pending'} | "
        f"Route: {route_plan['distance_km']} km ({route_plan['estimated_minutes']} min)."
    )

    # Create DeliveryOrder awaiting human approval & atomically reserve stock
    order_code = f"DLV-{uuid.uuid4().hex[:6].upper()}"
    delivery_order = DeliveryOrder(
        order_code=order_code,
        emergency_request_id=emergency.id,
        warehouse_id=res_plan["selected_warehouse_id"],
        vehicle_id=fleet_plan.get("vehicle_id"),
        status="pending_approval",
        proposed_by_agent="Central Orchestrator",
        route_json=route_plan,
        distance_km=route_plan["distance_km"],
        estimated_minutes=route_plan["estimated_minutes"],
        progress_percent=0,
        is_simulated=ctx.is_simulated,
        notes=(
            "Generated by 7-agent swarm. Requires authorized human approval before dispatch."
            + (f" Notes: {'; '.join(conflicts_resolved)}" if conflicts_resolved else "")
        ),
    )
    db.add(delivery_order)
    db.flush()

    for alloc in allocations:
        qty = alloc["allocated"]
        if qty > 0:
            reserve_stock(
                db,
                item_id=alloc["inventory_item_id"],
                quantity=qty,
                reference_type="delivery_proposal",
                reference_id=delivery_order.id,
                notes=f"Agent-proposed reservation for {order_code}",
                user=actor,
            )
            db.add(
                DeliveryItem(
                    delivery_order_id=delivery_order.id,
                    inventory_item_id=alloc["inventory_item_id"],
                    category=alloc["category"],
                    quantity_requested=alloc["requested"],
                    quantity_allocated=qty,
                    quantity_delivered=0,
                )
            )

    if fleet_plan.get("vehicle_id"):
        veh = db.query(Vehicle).filter(Vehicle.id == fleet_plan["vehicle_id"]).first()
        if veh:
            veh.availability_status = "assigned"
            veh.current_delivery_id = delivery_order.id
            veh.delivery_status = "awaiting_approval"
            db.add(
                VehicleHistory(
                    vehicle_id=veh.id,
                    delivery_order_id=delivery_order.id,
                    status="assigned",
                    location_name=veh.current_location,
                    latitude=veh.latitude,
                    longitude=veh.longitude,
                    notes=f"Staged for human approval on {order_code}",
                )
            )

    emergency.status = "awaiting_approval"

    unified_plan = {
        "execution_uuid": exec_uuid,
        "delivery_order_id": delivery_order.id,
        "delivery_order_code": order_code,
        "recommended_priority": em_analysis["recommended_priority"],
        "weather_risk": weather_plan["risk_level"],
        "warehouse": res_plan["warehouse_name"],
        "vehicle": fleet_plan.get("vehicle_code"),
        "distance_km": route_plan["distance_km"],
        "estimated_minutes": route_plan["estimated_minutes"],
        "conflicts_resolved": conflicts_resolved,
        "shortages": res_plan.get("shortages", []),
        "requires_human_approval": True,
    }

    db.add(
        AgentMessage(
            execution_id=execution.id,
            message_uuid=str(uuid.uuid4()),
            step_index=len(pipeline) + 1,
            sender_agent="Central Orchestrator",
            recipient_agent="Human Operator",
            status="success",
            payload_json=unified_plan,
            rationale=(
                f"Validated all 6 agent outputs, reserved supplies under {order_code}, "
                f"and submitted unified relief plan for mandatory human approval."
            ),
            duration_ms=6,
        )
    )

    execution.status = "awaiting_approval"
    execution.retry_count = total_retries
    execution.unified_plan_json = unified_plan
    execution.summary = (
        f"Unified proposal {order_code} ready for human approval: "
        f"{res_plan['warehouse_code']} -> {emergency.request_code} ({route_plan['distance_km']} km)."
    )
    execution.completed_at = datetime.now(timezone.utc)

    db.add(
        Notification(
            title=f"Human Approval Required: {order_code}",
            message=f"AI swarm prepared relief dispatch for {emergency.title} ({emergency.request_code}). Review & approve.",
            severity="warning",
            category="agent",
            link_path=f"/app/emergencies/{emergency.id}",
        )
    )
    write_audit_log(
        db,
        action="ORCHESTRATE_EMERGENCY",
        resource_type="agent_execution",
        resource_id=exec_uuid,
        user=actor,
        details={"emergency_id": emergency.id, "delivery_order": order_code},
    )
    db.commit()
    db.refresh(execution)
    return execution
