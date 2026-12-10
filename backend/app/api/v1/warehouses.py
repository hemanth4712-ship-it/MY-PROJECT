from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.audit import write_audit_log
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.inventory import Warehouse
from app.models.user import User
from app.schemas.inventory import InventoryItemOut, WarehouseCreate, WarehouseOut, WarehouseUpdate

router = APIRouter(prefix="/warehouses", tags=["Warehouses"])


def _serialize_warehouse(wh: Warehouse) -> WarehouseOut:
    total_stock = sum(i.stock_quantity for i in wh.inventory_items)
    total_avail = sum(i.available_quantity for i in wh.inventory_items)
    return WarehouseOut(
        id=wh.id,
        code=wh.code,
        name=wh.name,
        location_name=wh.location_name,
        latitude=wh.latitude,
        longitude=wh.longitude,
        storage_capacity=wh.storage_capacity,
        contact_name=wh.contact_name,
        contact_phone=wh.contact_phone,
        contact_email=wh.contact_email,
        operational_status=wh.operational_status,
        total_stock=total_stock,
        total_available=total_avail,
        created_at=wh.created_at,
    )


@router.get("", response_model=list[WarehouseOut])
def list_warehouses(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WarehouseOut]:
    warehouses = (
        db.query(Warehouse)
        .options(joinedload(Warehouse.inventory_items))
        .order_by(Warehouse.id.asc())
        .all()
    )
    return [_serialize_warehouse(wh) for wh in warehouses]


@router.post("", response_model=WarehouseOut, status_code=status.HTTP_201_CREATED)
def create_warehouse(
    payload: WarehouseCreate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> WarehouseOut:
    if db.query(Warehouse).filter(Warehouse.code == payload.code.strip()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Warehouse code already exists")
    wh = Warehouse(**payload.model_dump())
    db.add(wh)
    db.flush()
    write_audit_log(
        db,
        action="CREATE_WAREHOUSE",
        resource_type="warehouse",
        resource_id=str(wh.id),
        user=user,
        details={"code": wh.code, "name": wh.name},
    )
    db.commit()
    wh_loaded = db.query(Warehouse).options(joinedload(Warehouse.inventory_items)).filter(Warehouse.id == wh.id).first()
    return _serialize_warehouse(wh_loaded)


@router.get("/{warehouse_id}", response_model=WarehouseOut)
def get_warehouse(
    warehouse_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WarehouseOut:
    wh = (
        db.query(Warehouse)
        .options(joinedload(Warehouse.inventory_items))
        .filter(Warehouse.id == warehouse_id)
        .first()
    )
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    return _serialize_warehouse(wh)


@router.patch("/{warehouse_id}", response_model=WarehouseOut)
def update_warehouse(
    warehouse_id: int,
    payload: WarehouseUpdate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> WarehouseOut:
    wh = (
        db.query(Warehouse)
        .options(joinedload(Warehouse.inventory_items))
        .filter(Warehouse.id == warehouse_id)
        .first()
    )
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(wh, field, val)
    write_audit_log(
        db,
        action="UPDATE_WAREHOUSE",
        resource_type="warehouse",
        resource_id=str(wh.id),
        user=user,
        details=payload.model_dump(exclude_unset=True),
    )
    db.commit()
    db.refresh(wh)
    return _serialize_warehouse(wh)


@router.delete("/{warehouse_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_warehouse(
    warehouse_id: int,
    user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> None:
    wh = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    write_audit_log(db, action="DELETE_WAREHOUSE", resource_type="warehouse", resource_id=str(wh.id), user=user)
    db.delete(wh)
    db.commit()


@router.get("/{warehouse_id}/inventory", response_model=list[InventoryItemOut])
def get_warehouse_inventory(
    warehouse_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InventoryItemOut]:
    wh = (
        db.query(Warehouse)
        .options(joinedload(Warehouse.inventory_items))
        .filter(Warehouse.id == warehouse_id)
        .first()
    )
    if not wh:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
    return [
        InventoryItemOut(
            id=it.id,
            warehouse_id=it.warehouse_id,
            warehouse_name=wh.name,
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
        for it in wh.inventory_items
    ]
