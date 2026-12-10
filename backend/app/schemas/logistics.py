from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class VehicleCreate(BaseModel):
    vehicle_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=120)
    vehicle_type: str = Field(
        pattern="^(cargo_truck|rescue_van|water_tanker|medical_unit|helicopter|boat)$"
    )
    capacity_units: int = Field(gt=0)
    current_location: str = Field(min_length=2, max_length=180)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    availability_status: str = Field(
        default="available", pattern="^(available|assigned|in_transit|maintenance)$"
    )
    assigned_warehouse_id: Optional[int] = None


class VehicleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    vehicle_type: Optional[str] = Field(
        default=None, pattern="^(cargo_truck|rescue_van|water_tanker|medical_unit|helicopter|boat)$"
    )
    capacity_units: Optional[int] = Field(default=None, gt=0)
    current_location: Optional[str] = None
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    availability_status: Optional[str] = Field(
        default=None, pattern="^(available|assigned|in_transit|maintenance)$"
    )
    assigned_warehouse_id: Optional[int] = None
    delivery_status: Optional[str] = None


class VehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_code: str
    name: str
    vehicle_type: str
    capacity_units: int
    current_location: str
    latitude: float
    longitude: float
    availability_status: str
    assigned_warehouse_id: Optional[int]
    current_delivery_id: Optional[int]
    delivery_status: str
    created_at: datetime
    updated_at: datetime


class VehicleHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    delivery_order_id: Optional[int]
    status: str
    location_name: str
    latitude: float
    longitude: float
    notes: str
    recorded_at: datetime


class DeliveryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_item_id: int
    category: str
    quantity_requested: int
    quantity_allocated: int
    quantity_delivered: int


class DeliveryOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_code: str
    emergency_request_id: int
    warehouse_id: int
    vehicle_id: Optional[int]
    status: str
    proposed_by_agent: str
    approved_by_id: Optional[int]
    approved_at: Optional[datetime]
    route_json: dict[str, Any]
    distance_km: float
    estimated_minutes: int
    progress_percent: int
    is_simulated: bool
    notes: str
    created_at: datetime
    updated_at: datetime
    items: list[DeliveryItemOut] = []


class DeliveryActionRequest(BaseModel):
    notes: str = ""
