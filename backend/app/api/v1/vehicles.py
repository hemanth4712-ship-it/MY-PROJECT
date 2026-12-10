from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.audit import write_audit_log
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.logistics import Vehicle, VehicleHistory
from app.models.user import User
from app.schemas.logistics import VehicleCreate, VehicleHistoryOut, VehicleOut, VehicleUpdate

router = APIRouter(prefix="/vehicles", tags=["Fleet"])


@router.get("", response_model=list[VehicleOut])
def list_vehicles(
    availability_status: Optional[str] = Query(default=None),
    vehicle_type: Optional[str] = Query(default=None),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Vehicle]:
    query = db.query(Vehicle)
    if availability_status:
        query = query.filter(Vehicle.availability_status == availability_status)
    if vehicle_type:
        query = query.filter(Vehicle.vehicle_type == vehicle_type)
    return query.order_by(Vehicle.id.asc()).all()


@router.post("", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: VehicleCreate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> Vehicle:
    if db.query(Vehicle).filter(Vehicle.vehicle_code == payload.vehicle_code.strip()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle code already exists")
    vehicle = Vehicle(**payload.model_dump())
    db.add(vehicle)
    db.flush()
    db.add(
        VehicleHistory(
            vehicle_id=vehicle.id,
            status=vehicle.availability_status,
            location_name=vehicle.current_location,
            latitude=vehicle.latitude,
            longitude=vehicle.longitude,
            notes="Vehicle registered in fleet",
        )
    )
    write_audit_log(
        db,
        action="CREATE_VEHICLE",
        resource_type="vehicle",
        resource_id=str(vehicle.id),
        user=user,
        details={"code": vehicle.vehicle_code},
    )
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.patch("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(
    vehicle_id: int,
    payload: VehicleUpdate,
    user: User = Depends(require_roles("admin", "coordinator")),
    db: Session = Depends(get_db),
) -> Vehicle:
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(vehicle, field, val)

    db.add(
        VehicleHistory(
            vehicle_id=vehicle.id,
            delivery_order_id=vehicle.current_delivery_id,
            status=vehicle.availability_status,
            location_name=vehicle.current_location,
            latitude=vehicle.latitude,
            longitude=vehicle.longitude,
            notes=f"Updated by {user.full_name}",
        )
    )
    write_audit_log(db, action="UPDATE_VEHICLE", resource_type="vehicle", resource_id=str(vehicle.id), user=user)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(
    vehicle_id: int,
    user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
) -> None:
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found")
    if vehicle.availability_status == "in_transit":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cannot delete vehicle currently in transit")
    write_audit_log(db, action="DELETE_VEHICLE", resource_type="vehicle", resource_id=str(vehicle.id), user=user)
    db.delete(vehicle)
    db.commit()


@router.get("/{vehicle_id}/history", response_model=list[VehicleHistoryOut])
def get_vehicle_history(
    vehicle_id: int,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[VehicleHistory]:
    return (
        db.query(VehicleHistory)
        .filter(VehicleHistory.vehicle_id == vehicle_id)
        .order_by(VehicleHistory.id.desc())
        .all()
    )
