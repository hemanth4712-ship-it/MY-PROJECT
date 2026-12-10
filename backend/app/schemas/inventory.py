from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WarehouseCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=160)
    location_name: str = Field(min_length=2, max_length=200)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    storage_capacity: int = Field(gt=0)
    contact_name: str = "Duty Officer"
    contact_phone: str = "+1-555-0100"
    contact_email: str = "ops@resq.ai"
    operational_status: str = Field(default="operational", pattern="^(operational|limited|offline)$")


class WarehouseUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    location_name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    storage_capacity: Optional[int] = Field(default=None, gt=0)
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    operational_status: Optional[str] = Field(default=None, pattern="^(operational|limited|offline)$")


class InventoryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    warehouse_id: int
    warehouse_name: Optional[str] = None
    category: str
    item_name: str
    unit: str
    stock_quantity: int
    reserved_quantity: int
    available_quantity: int
    reorder_threshold: int
    is_low_stock: bool
    updated_at: datetime


class WarehouseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    location_name: str
    latitude: float
    longitude: float
    storage_capacity: int
    contact_name: str
    contact_phone: str
    contact_email: str
    operational_status: str
    total_stock: int = 0
    total_available: int = 0
    created_at: datetime


class InventoryCreate(BaseModel):
    warehouse_id: int
    category: str = Field(
        pattern="^(food_packages|drinking_water|medicines|first_aid_kits|blankets|hygiene_kits)$"
    )
    item_name: str = Field(min_length=2, max_length=140)
    unit: str = "units"
    stock_quantity: int = Field(ge=0)
    reorder_threshold: int = Field(ge=0, default=150)


class InventoryAdjustRequest(BaseModel):
    transaction_type: str = Field(pattern="^(restock|adjustment|release)$")
    quantity: int = Field(gt=0)
    notes: str = ""


class InventoryAllocateRequest(BaseModel):
    inventory_item_id: int
    quantity: int = Field(gt=0)
    reference_type: str = "manual_allocation"
    reference_id: Optional[int] = None
    notes: str = ""


class InventoryTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_item_id: int
    warehouse_id: int
    transaction_type: str
    quantity_delta: int
    balance_after: int
    reference_type: Optional[str]
    reference_id: Optional[int]
    notes: str
    created_at: datetime
