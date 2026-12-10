from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.inventory import InventoryItem, InventoryTransaction, Warehouse
from app.models.user import User
from app.schemas.inventory import (
    InventoryAdjustRequest,
    InventoryAllocateRequest,
    InventoryCreate,
    InventoryItemOut,
    InventoryTransactionOut,
)
from app.services.inventory_service import adjust_inventory, reserve_stock

router = APIRouter(prefix="/inventory", tags=["Inventory"])


def _to_item_out(it: InventoryItem) -> InventoryItemOut:
    return InventoryItemOut(
        id=it.id,
        warehouse_id=it.warehouse_id,
        warehouse_name=it.warehouse.name if it.warehouse else None,
        category=it.category,
        item_name=it.item_name,
        unit=it.unit,
        stock_quantity=it.stock_quantity,
        reserved_quantity=it.reserved_quantity,
        available_quantity=it.available_quantity,
        reorder_threshold=it.reorder_threshold,
        is_low_stock=it.is_low_stock,
        updated_at=it.updated_at,
    )


@router.get("", response_model=list[InventoryItemOut])
def list_inventory(
    warehouse_id: Optional[int] = Query(default=None),
    category: Optional[str] = Query(default=None),
    low_stock_only: bool = Query(default=False),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InventoryItemOut]:
    query = db.query(InventoryItem).options(joinedload(InventoryItem.warehouse))
    if warehouse_id:
        query = query.filter(InventoryItem.warehouse_id == warehouse_id)
    if category:
        query = query.filter(InventoryItem.category == category)
    items = query.order_by(InventoryItem.warehouse_id.asc(), InventoryItem.category.asc()).all()
    if low_stock_only:
        items = [it for it in items if it.is_low_stock]
    return [_to_item_out(it) for it in items]


@router.post("", response_model=InventoryItemOut, status_code=status.HTTP_201_CREATED)
def create_inventory_item(
    payload: InventoryCreate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> InventoryItemOut:
    wh = db.query(Warehouse).filter(Warehouse.id == payload.warehouse_id).first()
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    existing = (
        db.query(InventoryItem)
        .filter(InventoryItem.warehouse_id == payload.warehouse_id, InventoryItem.category == payload.category)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Inventory category already exists in this warehouse; use restock instead.",
        )
    item = InventoryItem(
        warehouse_id=payload.warehouse_id,
        category=payload.category,
        item_name=payload.item_name,
        unit=payload.unit,
        stock_quantity=payload.stock_quantity,
        reserved_quantity=0,
        reorder_threshold=payload.reorder_threshold,
    )
    db.add(item)
    db.flush()
    db.add(
        InventoryTransaction(
            inventory_item_id=item.id,
            warehouse_id=item.warehouse_id,
            transaction_type="restock",
            quantity_delta=payload.stock_quantity,
            balance_after=item.available_quantity,
            reference_type="create",
            notes="Initial inventory item creation",
            performed_by_id=user.id,
        )
    )
    db.commit()
    loaded = db.query(InventoryItem).options(joinedload(InventoryItem.warehouse)).filter(InventoryItem.id == item.id).first()
    return _to_item_out(loaded)


@router.post("/{item_id}/adjust", response_model=InventoryItemOut)
def adjust_item(
    item_id: int,
    payload: InventoryAdjustRequest,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> InventoryItemOut:
    item = adjust_inventory(
        db,
        item_id=item_id,
        transaction_type=payload.transaction_type,
        quantity=payload.quantity,
        notes=payload.notes,
        user=user,
    )
    db.commit()
    loaded = db.query(InventoryItem).options(joinedload(InventoryItem.warehouse)).filter(InventoryItem.id == item.id).first()
    return _to_item_out(loaded)


@router.post("/allocate", response_model=InventoryItemOut)
def allocate_stock(
    payload: InventoryAllocateRequest,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> InventoryItemOut:
    item = reserve_stock(
        db,
        item_id=payload.inventory_item_id,
        quantity=payload.quantity,
        reference_type=payload.reference_type,
        reference_id=payload.reference_id,
        notes=payload.notes,
        user=user,
    )
    db.commit()
    loaded = db.query(InventoryItem).options(joinedload(InventoryItem.warehouse)).filter(InventoryItem.id == item.id).first()
    return _to_item_out(loaded)


@router.get("/transactions", response_model=list[InventoryTransactionOut])
def list_transactions(
    warehouse_id: Optional[int] = Query(default=None),
    limit: int = Query(default=100, le=500),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InventoryTransaction]:
    query = db.query(InventoryTransaction)
    if warehouse_id:
        query = query.filter(InventoryTransaction.warehouse_id == warehouse_id)
    return query.order_by(InventoryTransaction.id.desc()).limit(limit).all()
