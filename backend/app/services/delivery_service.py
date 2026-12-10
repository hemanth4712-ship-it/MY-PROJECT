from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.audit import write_audit_log
from app.models.emergency import EmergencyRequest
from app.models.logistics import DeliveryOrder, Vehicle, VehicleHistory
from app.models.system import Notification
from app.models.user import User
from app.services.inventory_service import dispatch_reserved_stock, release_stock


def approve_delivery_order(
    db: Session,
    *,
    order_id: int,
    approver: User,
    notes: str = "",
) -> DeliveryOrder:
    order = (
        db.query(DeliveryOrder)
        .options(joinedload(DeliveryOrder.items), joinedload(DeliveryOrder.vehicle))
        .filter(DeliveryOrder.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery order not found")
    if order.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Delivery order {order.order_code} is '{order.status}', not awaiting approval",
        )

    # Deduct reserved inventory inside the same DB transaction
    for item in order.items:
        if item.quantity_allocated > 0:
            dispatch_reserved_stock(
                db,
                item_id=item.inventory_item_id,
                quantity=item.quantity_allocated,
                reference_type="delivery_order",
                reference_id=order.id,
                notes=f"Approved dispatch for {order.order_code}",
                user=approver,
            )

    order.status = "in_transit"
    order.approved_by_id = approver.id
    order.approved_at = datetime.now(timezone.utc)
    order.progress_percent = 15
    if notes:
        order.notes = f"{order.notes}\nApproved: {notes}".strip()

    if order.vehicle:
        order.vehicle.availability_status = "in_transit"
        order.vehicle.current_delivery_id = order.id
        order.vehicle.delivery_status = "en_route"
        db.add(
            VehicleHistory(
                vehicle_id=order.vehicle.id,
                delivery_order_id=order.id,
                status="in_transit",
                location_name=order.vehicle.current_location,
                latitude=order.vehicle.latitude,
                longitude=order.vehicle.longitude,
                notes=f"Human-approved dispatch for {order.order_code}",
            )
        )

    emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == order.emergency_request_id).first()
    if emergency:
        emergency.status = "dispatched"

    db.add(
        Notification(
            title=f"Delivery Approved & Dispatched: {order.order_code}",
            message=f"Authorized by {approver.full_name}. Relief convoy is now en route.",
            severity="success",
            category="delivery",
            link_path="/app/fleet",
        )
    )
    write_audit_log(
        db,
        action="APPROVE_DELIVERY",
        resource_type="delivery_order",
        resource_id=str(order.id),
        user=approver,
        details={"order_code": order.order_code, "is_simulated": order.is_simulated},
    )
    db.commit()
    db.refresh(order)
    return order


def reject_delivery_order(
    db: Session,
    *,
    order_id: int,
    actor: User,
    notes: str = "",
) -> DeliveryOrder:
    order = (
        db.query(DeliveryOrder)
        .options(joinedload(DeliveryOrder.items), joinedload(DeliveryOrder.vehicle))
        .filter(DeliveryOrder.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery order not found")
    if order.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot reject order in status '{order.status}'",
        )

    for item in order.items:
        if item.quantity_allocated > 0:
            release_stock(
                db,
                item_id=item.inventory_item_id,
                quantity=item.quantity_allocated,
                reference_type="delivery_order_rejected",
                reference_id=order.id,
                notes=f"Released reservation from rejected {order.order_code}",
                user=actor,
            )

    if order.vehicle:
        order.vehicle.availability_status = "available"
        order.vehicle.current_delivery_id = None
        order.vehicle.delivery_status = "idle"
        db.add(
            VehicleHistory(
                vehicle_id=order.vehicle.id,
                delivery_order_id=order.id,
                status="available",
                location_name=order.vehicle.current_location,
                latitude=order.vehicle.latitude,
                longitude=order.vehicle.longitude,
                notes=f"Released from rejected order {order.order_code}",
            )
        )

    order.status = "rejected"
    if notes:
        order.notes = f"{order.notes}\nRejected: {notes}".strip()

    emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == order.emergency_request_id).first()
    if emergency and emergency.status == "awaiting_approval":
        emergency.status = "open"

    write_audit_log(
        db,
        action="REJECT_DELIVERY",
        resource_type="delivery_order",
        resource_id=str(order.id),
        user=actor,
        details={"order_code": order.order_code, "notes": notes},
    )
    db.commit()
    db.refresh(order)
    return order


def advance_delivery_progress(
    db: Session,
    *,
    order_id: int,
    step_percent: int = 35,
    actor: Optional[User] = None,
) -> DeliveryOrder:
    order = (
        db.query(DeliveryOrder)
        .options(joinedload(DeliveryOrder.items), joinedload(DeliveryOrder.vehicle))
        .filter(DeliveryOrder.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery order not found")
    if order.status not in {"approved", "in_transit"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Delivery {order.order_code} must be in_transit to advance (current: {order.status})",
        )

    new_progress = min(100, order.progress_percent + step_percent)
    order.progress_percent = new_progress

    waypoints = (order.route_json or {}).get("waypoints") or []
    if waypoints and order.vehicle:
        idx = min(len(waypoints) - 1, int((new_progress / 100.0) * (len(waypoints) - 1)))
        lat, lon = waypoints[idx][0], waypoints[idx][1]
        order.vehicle.latitude = float(lat)
        order.vehicle.longitude = float(lon)
        order.vehicle.current_location = (
            "Arrived at Drop Zone" if new_progress >= 100 else f"En Route ({new_progress}%)"
        )

    if new_progress >= 100:
        order.status = "delivered"
        for item in order.items:
            item.quantity_delivered = item.quantity_allocated

        if order.vehicle:
            order.vehicle.availability_status = "available"
            order.vehicle.current_delivery_id = None
            order.vehicle.delivery_status = "completed"
            db.add(
                VehicleHistory(
                    vehicle_id=order.vehicle.id,
                    delivery_order_id=order.id,
                    status="completed",
                    location_name=order.vehicle.current_location,
                    latitude=order.vehicle.latitude,
                    longitude=order.vehicle.longitude,
                    notes=f"Completed delivery {order.order_code}",
                )
            )

        emergency = db.query(EmergencyRequest).filter(EmergencyRequest.id == order.emergency_request_id).first()
        if emergency:
            emergency.status = "resolved"

        db.add(
            Notification(
                title=f"Delivery Completed: {order.order_code}",
                message=f"All allocated relief supplies delivered for Emergency #{order.emergency_request_id}.",
                severity="success",
                category="delivery",
                link_path="/app/emergencies",
            )
        )
    elif order.vehicle:
        db.add(
            VehicleHistory(
                vehicle_id=order.vehicle.id,
                delivery_order_id=order.id,
                status="in_transit",
                location_name=order.vehicle.current_location,
                latitude=order.vehicle.latitude,
                longitude=order.vehicle.longitude,
                notes=f"Delivery progress {new_progress}%",
            )
        )

    if actor:
        write_audit_log(
            db,
            action="ADVANCE_DELIVERY",
            resource_type="delivery_order",
            resource_id=str(order.id),
            user=actor,
            details={"progress_percent": new_progress, "status": order.status},
        )
    db.commit()
    db.refresh(order)
    return order
