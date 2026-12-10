from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.agents.orchestrator import orchestrate_emergency_response
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.agent import AgentExecution
from app.models.user import User
from app.schemas.operations import AgentExecutionOut
from app.services.weather_service import fetch_weather_assessment

router = APIRouter(prefix="/agents", tags=["AI Agents"])


@router.get("/executions", response_model=list[AgentExecutionOut])
def list_executions(
    limit: int = Query(default=20, le=100),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AgentExecution]:
    return (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .order_by(AgentExecution.id.desc())
        .limit(limit)
        .all()
    )


@router.get("/executions/{execution_id}", response_model=AgentExecutionOut)
def get_execution(
    execution_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AgentExecution:
    ex = (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .filter(AgentExecution.id == execution_id)
        .first()
    )
    if not ex:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execution not found")
    return ex


@router.post("/orchestrate/{emergency_id}", response_model=AgentExecutionOut)
def run_orchestration(
    emergency_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> AgentExecution:
    ex = orchestrate_emergency_response(
        db,
        emergency_id=emergency_id,
        trigger_source="agent_network_console",
        actor=user,
    )
    return (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .filter(AgentExecution.id == ex.id)
        .first()
    )


@router.post("/executions/{execution_id}/retry", response_model=AgentExecutionOut)
def retry_execution(
    execution_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> AgentExecution:
    prev = db.query(AgentExecution).filter(AgentExecution.id == execution_id).first()
    if not prev or not prev.emergency_request_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Retryable execution not found")
    ex = orchestrate_emergency_response(
        db,
        emergency_id=prev.emergency_request_id,
        trigger_source=f"retry:{prev.execution_uuid}",
        actor=user,
    )
    return (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .filter(AgentExecution.id == ex.id)
        .first()
    )


@router.post("/weather/check")
def run_weather_check(
    latitude: float = Query(default=13.0827, ge=-90.0, le=90.0),
    longitude: float = Query(default=80.2707, ge=-180.0, le=180.0),
    location_name: str = Query(default="Chennai Operational Sector"),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    result = fetch_weather_assessment(
        db,
        latitude=latitude,
        longitude=longitude,
        location_name=location_name,
        emit_alert=True,
    )
    db.commit()
    return result
