from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.inventory import InventoryItem, InventoryTransaction
from app.models.system import Notification
from app.models.user import User


def _lock_inventory_item(db: Session, item_id: int) -> InventoryItem:
    settings = get_settings()
    query = db.query(InventoryItem).filter(InventoryItem.id == item_id)
    if not settings.is_sqlite:
        query = query.with_for_update()
    item = query.first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found")
    return item


def _maybe_create_low_stock_alert(db: Session, item: InventoryItem) -> None:
    if item.available_quantity <= item.reorder_threshold:
        db.add(
            Notification(
                title=f"Low Stock Alert: {item.item_name}",
                message=(
                    f"Warehouse #{item.warehouse_id} has {item.available_quantity} {item.unit} "
                    f"available (threshold: {item.reorder_threshold})."
                ),
                severity="warning" if item.available_quantity > 0 else "critical",
                category="inventory",
                link_path="/app/resources",
            )
        )


def adjust_inventory(
    db: Session,
    *,
    item_id: int,
    transaction_type: str,
    quantity: int,
    notes: str = "",
    user: Optional[User] = None,
) -> InventoryItem:
    item = _lock_inventory_item(db, item_id)
    if transaction_type == "restock":
        item.stock_quantity += quantity
        delta = quantity
    elif transaction_type == "adjustment":
        if item.stock_quantity - quantity < item.reserved_quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot reduce stock below currently reserved quantity",
            )
        item.stock_quantity -= quantity
        delta = -quantity
    elif transaction_type == "release":
        release_amt = min(quantity, item.reserved_quantity)
        item.reserved_quantity -= release_amt
        delta = release_amt
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported transaction type")

    db.add(
        InventoryTransaction(
            inventory_item_id=item.id,
            warehouse_id=item.warehouse_id,
            transaction_type=transaction_type,
            quantity_delta=delta,
            balance_after=item.available_quantity,
            reference_type="manual",
            notes=notes or f"{transaction_type.title()} of {quantity} {item.unit}",
            performed_by_id=user.id if user else None,
        )
    )
    _maybe_create_low_stock_alert(db, item)
    db.flush()
    return item


def reserve_stock(
    db: Session,
    *,
    item_id: int,
    quantity: int,
    reference_type: str,
    reference_id: Optional[int] = None,
    notes: str = "",
    user: Optional[User] = None,
) -> InventoryItem:
    if quantity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reservation quantity must be positive")
    item = _lock_inventory_item(db, item_id)
    if item.available_quantity < quantity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Insufficient available stock for {item.item_name}: "
                f"requested {quantity}, available {item.available_quantity}"
            ),
        )
    item.reserved_quantity += quantity
    db.add(
        InventoryTransaction(
            inventory_item_id=item.id,
            warehouse_id=item.warehouse_id,
            transaction_type="reserve",
            quantity_delta=-quantity,
            balance_after=item.available_quantity,
            reference_type=reference_type,
            reference_id=reference_id,
            notes=notes or f"Reserved {quantity} {item.unit}",
            performed_by_id=user.id if user else None,
        )
    )
    _maybe_create_low_stock_alert(db, item)
    db.flush()
    return item


def release_stock(
    db: Session,
    *,
    item_id: int,
    quantity: int,
    reference_type: str,
    reference_id: Optional[int] = None,
    notes: str = "",
    user: Optional[User] = None,
) -> InventoryItem:
    item = _lock_inventory_item(db, item_id)
    release_amt = min(quantity, item.reserved_quantity)
    if release_amt <= 0:
        return item
    item.reserved_quantity -= release_amt
    db.add(
        InventoryTransaction(
            inventory_item_id=item.id,
            warehouse_id=item.warehouse_id,
            transaction_type="release",
            quantity_delta=release_amt,
            balance_after=item.available_quantity,
            reference_type=reference_type,
            reference_id=reference_id,
            notes=notes or f"Released {release_amt} {item.unit}",
            performed_by_id=user.id if user else None,
        )
    )
    db.flush()
    return item


def dispatch_reserved_stock(
    db: Session,
    *,
    item_id: int,
    quantity: int,
    reference_type: str,
    reference_id: Optional[int] = None,
    notes: str = "",
    user: Optional[User] = None,
) -> InventoryItem:
    item = _lock_inventory_item(db, item_id)
    dispatch_amt = min(quantity, item.reserved_quantity, item.stock_quantity)
    if dispatch_amt < quantity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot dispatch {quantity} {item.unit}; reserved={item.reserved_quantity}, stock={item.stock_quantity}",
        )
    item.reserved_quantity -= dispatch_amt
    item.stock_quantity -= dispatch_amt
    db.add(
        InventoryTransaction(
            inventory_item_id=item.id,
            warehouse_id=item.warehouse_id,
            transaction_type="dispatch",
            quantity_delta=-dispatch_amt,
            balance_after=item.available_quantity,
            reference_type=reference_type,
            reference_id=reference_id,
            notes=notes or f"Dispatched {dispatch_amt} {item.unit}",
            performed_by_id=user.id if user else None,
        )
    )
    _maybe_create_low_stock_alert(db, item)
    db.flush()
    return item
