import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.agents.orchestrator import orchestrate_emergency_response
from app.core.audit import write_audit_log
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.agent import AgentExecution
from app.models.emergency import EmergencyRequest
from app.models.logistics import DeliveryOrder
from app.models.user import User
from app.schemas.emergency import EmergencyCreate, EmergencyOut, EmergencyUpdate
from app.schemas.logistics import DeliveryOrderOut
from app.schemas.operations import AgentExecutionOut

router = APIRouter(prefix="/emergencies", tags=["Emergencies"])


@router.get("", response_model=list[EmergencyOut])
def list_emergencies(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    priority: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[EmergencyRequest]:
    query = db.query(EmergencyRequest)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                EmergencyRequest.title.ilike(term),
                EmergencyRequest.location_name.ilike(term),
                EmergencyRequest.request_code.ilike(term),
            )
        )
    if status_filter:
        query = query.filter(EmergencyRequest.status == status_filter)
    if priority:
        query = query.filter(EmergencyRequest.priority == priority)
    if category:
        query = query.filter(EmergencyRequest.disaster_category == category)
    return query.order_by(EmergencyRequest.id.desc()).all()


@router.post("", response_model=EmergencyOut, status_code=status.HTTP_201_CREATED)
def create_emergency(
    payload: EmergencyCreate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> EmergencyRequest:
    code = f"EMR-{uuid.uuid4().hex[:6].upper()}"
    em = EmergencyRequest(
        request_code=code,
        title=payload.title,
        disaster_category=payload.disaster_category,
        location_name=payload.location_name,
        latitude=payload.latitude,
        longitude=payload.longitude,
        affected_people=payload.affected_people,
        food_required=payload.food_required,
        water_required=payload.water_required,
        medicine_required=payload.medicine_required,
        description=payload.description,
        image_url=payload.image_url,
        priority=payload.priority,
        status="open",
        created_by_id=user.id,
    )
    db.add(em)
    db.flush()
    write_audit_log(
        db,
        action="CREATE_EMERGENCY",
        resource_type="emergency_request",
        resource_id=str(em.id),
        user=user,
        details={"request_code": code, "title": payload.title},
    )
    db.commit()
    db.refresh(em)
    return em


@router.get("/{emergency_id}", response_model=EmergencyOut)
def get_emergency(
    emergency_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmergencyRequest:
    em = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    if not em:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found")
    return em


@router.patch("/{emergency_id}", response_model=EmergencyOut)
def update_emergency(
    emergency_id: int,
    payload: EmergencyUpdate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> EmergencyRequest:
    em = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    if not em:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(em, field, value)

    write_audit_log(
        db,
        action="UPDATE_EMERGENCY",
        resource_type="emergency_request",
        resource_id=str(em.id),
        user=user,
        details=payload.model_dump(exclude_unset=True),
    )
    db.commit()
    db.refresh(em)
    return em


@router.delete("/{emergency_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_emergency(
    emergency_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> None:
    em = db.query(EmergencyRequest).filter(EmergencyRequest.id == emergency_id).first()
    if not em:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found")
    write_audit_log(
        db,
        action="DELETE_EMERGENCY",
        resource_type="emergency_request",
        resource_id=str(em.id),
        user=user,
        details={"request_code": em.request_code},
    )
    db.delete(em)
    db.commit()


@router.post("/{emergency_id}/analyze", response_model=AgentExecutionOut)
def trigger_emergency_ai_analysis(
    emergency_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> AgentExecution:
    execution = orchestrate_emergency_response(
        db,
        emergency_id=emergency_id,
        trigger_source="emergency_console",
        actor=user,
    )
    return (
        db.query(AgentExecution)
        .options(joinedload(AgentExecution.messages))
        .filter(AgentExecution.id == execution.id)
        .first()
    )


@router.get("/{emergency_id}/deliveries", response_model=list[DeliveryOrderOut])
def list_emergency_deliveries(
    emergency_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DeliveryOrder]:
    return (
        db.query(DeliveryOrder)
        .options(joinedload(DeliveryOrder.items))
        .filter(DeliveryOrder.emergency_request_id == emergency_id)
        .order_by(DeliveryOrder.id.desc())
        .all()
    )
