import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.agents.orchestrator import orchestrate_emergency_response
from app.core.audit import write_audit_log
from app.models import (
    AgentExecution,
    DeliveryOrder,
    DisasterEvent,
    EmergencyRequest,
    Notification,
    RoadClosure,
    SimulationSession,
    Vehicle,
    VehicleHistory,
)
from app.services.delivery_service import advance_delivery_progress
from app.services.inventory_service import release_stock
from app.simulation.scenarios import SCENARIOS


def start_simulation(db: Session, *, scenario_key: str, user) -> SimulationSession:
    if scenario_key not in SCENARIOS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown simulation scenario")

    spec = SCENARIOS[scenario_key]
    session_code = f"SIM-{scenario_key.upper()[:3]}-{uuid.uuid4().hex[:5].upper()}"

    event = DisasterEvent(
        title=spec["event_title"],
        category=spec["category"],
        severity=spec["severity"],
        epicenter_lat=spec["epicenter_lat"],
        epicenter_lon=spec["epicenter_lon"],
        radius_km=spec["radius_km"],
        status="active",
        is_simulated=True,
        metadata_json={**spec["weather"], "scenario_key": scenario_key},
    )
    db.add(event)
    db.flush()

    session = SimulationSession(
        session_code=session_code,
        scenario_key=scenario_key,
        scenario_name=spec["name"],
        disaster_event_id=event.id,
        status="running",
        current_step=1,
        state_json={},
        report_json={},
        started_by_id=user.id if user else None,
    )
    db.add(session)
    db.flush()

    logs: list[str] = [
        f"[Step 1] Loaded {spec['name']} ({session_code})",
        f"[Step 2] Weather telemetry: {spec['weather']['condition']} ({spec['weather']['rainfall_mm_hr']} mm/hr, {spec['weather']['wind_kph']} km/h)",
    ]

    closure_ids: list[int] = []
    for rc in spec["road_closures"]:
        closure = RoadClosure(
            name=rc["name"],
            latitude=rc["latitude"],
            longitude=rc["longitude"],
            radius_km=rc["radius_km"],
            severity=rc["severity"],
            reason=rc["reason"],
            is_active=True,
            is_simulated=True,
        )
        db.add(closure)
        db.flush()
        closure_ids.append(closure.id)
        logs.append(f"[Step 3] Injected simulated road closure: {closure.name}")

    emergency_ids: list[int] = []
    execution_ids: list[int] = []
    delivery_order_ids: list[int] = []

    for em_spec in spec["emergencies"]:
        em = EmergencyRequest(
            request_code=f"SIM-{uuid.uuid4().hex[:5].upper()}",
            title=em_spec["title"],
            disaster_category=em_spec["disaster_category"],
            disaster_event_id=event.id,
            location_name=em_spec["location_name"],
            latitude=em_spec["latitude"],
            longitude=em_spec["longitude"],
            affected_people=em_spec["affected_people"],
            food_required=em_spec["food_required"],
            water_required=em_spec["water_required"],
            medicine_required=em_spec["medicine_required"],
            description=em_spec["description"],
            status="open",
            priority="critical",
            is_simulated=True,
            created_by_id=user.id if user else None,
        )
        db.add(em)
        db.flush()
        emergency_ids.append(em.id)
        logs.append(f"[Step 4] Generated simulated emergency {em.request_code}: {em.title}")

        execution = orchestrate_emergency_response(
            db,
            emergency_id=em.id,
            trigger_source=f"simulation:{session_code}",
            simulation_session_id=session.id,
            scenario_weather=spec["weather"],
            actor=user,
        )
        execution_ids.append(execution.id)
        dlv_id = (execution.unified_plan_json or {}).get("delivery_order_id")
        if dlv_id:
            delivery_order_ids.append(dlv_id)
        logs.append(f"[Steps 5-10] 7-Agent swarm completed {execution.execution_uuid}: {execution.summary}")

    logs.append("[Step 11] Delivery proposals queued for mandatory Human Approval before simulated dispatch.")

    session.status = "awaiting_approval"
    session.current_step = 11
    session.state_json = {
        "previous_status": "awaiting_approval",
        "emergency_ids": emergency_ids,
        "execution_ids": execution_ids,
        "delivery_order_ids": delivery_order_ids,
        "closure_ids": closure_ids,
        "logs": logs,
    }

    db.add(
        Notification(
            title=f"Simulation Ready for Approval: {spec['name']}",
            message=f"{len(delivery_order_ids)} simulated delivery proposals awaiting human approval in Live Simulation.",
            severity="info",
            category="simulation",
            link_path="/app/simulation",
        )
    )
    write_audit_log(
        db,
        action="START_SIMULATION",
        resource_type="simulation_session",
        resource_id=session_code,
        user=user,
        details={"scenario": scenario_key, "emergencies": emergency_ids},
    )
    db.commit()
    db.refresh(session)
    return session


def pause_simulation(db: Session, *, session_id: int, user) -> SimulationSession:
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation session not found")
    if session.status in {"completed", "reset", "paused"}:
        return session

    state = dict(session.state_json or {})
    state["previous_status"] = session.status
    logs = list(state.get("logs", []))
    logs.append(f"[Paused] Simulation paused by {user.full_name if user else 'operator'}.")
    state["logs"] = logs
    session.state_json = state
    session.status = "paused"
    db.commit()
    db.refresh(session)
    return session


def resume_simulation(db: Session, *, session_id: int, user) -> SimulationSession:
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation session not found")
    if session.status != "paused":
        return session

    state = dict(session.state_json or {})
    prev = state.get("previous_status", "awaiting_approval")
    logs = list(state.get("logs", []))
    logs.append(f"[Resumed] Simulation resumed into '{prev}' state.")
    state["logs"] = logs
    session.state_json = state
    session.status = prev
    db.commit()
    db.refresh(session)
    return session


def step_simulation(db: Session, *, session_id: int, user) -> SimulationSession:
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation session not found")
    if session.status == "paused":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Resume simulation before stepping")
    if session.status in {"completed", "reset"}:
        return session

    state = dict(session.state_json or {})
    order_ids = state.get("delivery_order_ids", [])
    orders = db.query(DeliveryOrder).filter(DeliveryOrder.id.in_(order_ids)).all() if order_ids else []

    pending = [o for o in orders if o.status == "pending_approval"]
    if pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{len(pending)} simulated delivery proposal(s) still require Human Approval before execution.",
        )

    logs = list(state.get("logs", []))
    in_transit = [o for o in orders if o.status in {"approved", "in_transit"}]
    for o in in_transit:
        updated = advance_delivery_progress(db, order_id=o.id, step_percent=50, actor=user)
        logs.append(
            f"[Step 12] Simulated convoy {updated.order_code} advanced to {updated.progress_percent}% ({updated.status})."
        )

    refreshed_orders = db.query(DeliveryOrder).options(joinedload(DeliveryOrder.items)).filter(DeliveryOrder.id.in_(order_ids)).all()
    all_done = all(o.status in {"delivered", "rejected", "cancelled"} for o in refreshed_orders)

    if all_done:
        delivered_orders = [o for o in refreshed_orders if o.status == "delivered"]
        total_units = sum(it.quantity_delivered for o in delivered_orders for it in o.items)
        total_km = round(sum(o.distance_km for o in delivered_orders), 2)
        logs.append(f"[Steps 13-14] Simulation completed: {len(delivered_orders)} deliveries, {total_units} supply units delivered.")
        session.status = "completed"
        session.current_step = 14
        session.completed_at = datetime.now(timezone.utc)
        session.report_json = {
            "session_code": session.session_code,
            "scenario_name": session.scenario_name,
            "emergencies_generated": len(state.get("emergency_ids", [])),
            "deliveries_completed": len(delivered_orders),
            "deliveries_rejected": sum(1 for o in refreshed_orders if o.status == "rejected"),
            "total_units_delivered": total_units,
            "total_route_km": total_km,
            "agent_executions": len(state.get("execution_ids", [])),
            "completed_at": session.completed_at.isoformat(),
        }
    else:
        session.status = "executing"
        session.current_step = 12

    state["logs"] = logs
    session.state_json = state
    db.commit()
    db.refresh(session)
    return session


def reset_simulation(db: Session, *, session_id: int, user) -> SimulationSession:
    session = db.query(SimulationSession).filter(SimulationSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation session not found")

    state = dict(session.state_json or {})
    order_ids = state.get("delivery_order_ids", [])
    emergency_ids = state.get("emergency_ids", [])
    closure_ids = state.get("closure_ids", [])

    if order_ids:
        orders = (
            db.query(DeliveryOrder)
            .options(joinedload(DeliveryOrder.items), joinedload(DeliveryOrder.vehicle))
            .filter(DeliveryOrder.id.in_(order_ids))
            .all()
        )
        for o in orders:
            if o.status == "pending_approval":
                for it in o.items:
                    release_stock(
                        db,
                        item_id=it.inventory_item_id,
                        quantity=it.quantity_allocated,
                        reference_type="simulation_reset",
                        reference_id=o.id,
                        notes=f"Simulation {session.session_code} reset",
                        user=user,
                    )
            if o.vehicle:
                o.vehicle.availability_status = "available"
                o.vehicle.current_delivery_id = None
                o.vehicle.delivery_status = "idle"
                db.add(
                    VehicleHistory(
                        vehicle_id=o.vehicle.id,
                        status="available",
                        location_name=o.vehicle.current_location,
                        latitude=o.vehicle.latitude,
                        longitude=o.vehicle.longitude,
                        notes=f"Reset after simulation {session.session_code}",
                    )
                )
            db.delete(o)
        db.flush()

    if emergency_ids:
        db.query(EmergencyRequest).filter(EmergencyRequest.id.in_(emergency_ids)).delete(synchronize_session=False)
    if closure_ids:
        db.query(RoadClosure).filter(RoadClosure.id.in_(closure_ids)).delete(synchronize_session=False)
    if session.disaster_event_id:
        db.query(DisasterEvent).filter(DisasterEvent.id == session.disaster_event_id).delete(synchronize_session=False)
        session.disaster_event_id = None

    logs = list(state.get("logs", []))
    logs.append(f"[Reset] Simulation artifacts cleaned and reservations released by {user.full_name if user else 'operator'}.")
    state["logs"] = logs
    session.state_json = state
    session.status = "reset"
    session.current_step = 0

    write_audit_log(
        db,
        action="RESET_SIMULATION",
        resource_type="simulation_session",
        resource_id=session.session_code,
        user=user,
    )
    db.commit()
    db.refresh(session)
    return session
