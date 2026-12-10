from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.logistics import DeliveryOrder
from app.models.user import User
from app.schemas.logistics import DeliveryActionRequest, DeliveryOrderOut
from app.services.delivery_service import (
    advance_delivery_progress,
    approve_delivery_order,
    reject_delivery_order,
)

router = APIRouter(prefix="/deliveries", tags=["Deliveries"])


@router.get("", response_model=list[DeliveryOrderOut])
def list_deliveries(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DeliveryOrder]:
    query = db.query(DeliveryOrder).options(joinedload(DeliveryOrder.items))
    if status_filter:
        query = query.filter(DeliveryOrder.status == status_filter)
    return query.order_by(DeliveryOrder.id.desc()).all()


@router.get("/{order_id}", response_model=DeliveryOrderOut)
def get_delivery(
    order_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeliveryOrder:
    order = (
        db.query(DeliveryOrder)
        .options(joinedload(DeliveryOrder.items))
        .filter(DeliveryOrder.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery order not found")
    return order


@router.post("/{order_id}/approve", response_model=DeliveryOrderOut)
def approve_delivery(
    order_id: int,
    payload: DeliveryActionRequest = DeliveryActionRequest(),
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> DeliveryOrder:
    return approve_delivery_order(db, order_id=order_id, approver=user, notes=payload.notes)


@router.post("/{order_id}/reject", response_model=DeliveryOrderOut)
def reject_delivery(
    order_id: int,
    payload: DeliveryActionRequest = DeliveryActionRequest(),
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> DeliveryOrder:
    return reject_delivery_order(db, order_id=order_id, actor=user, notes=payload.notes)


@router.post("/{order_id}/advance", response_model=DeliveryOrderOut)
def advance_delivery(
    order_id: int,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> DeliveryOrder:
    return advance_delivery_progress(db, order_id=order_id, step_percent=45, actor=user)
