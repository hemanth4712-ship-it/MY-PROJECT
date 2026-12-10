from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    vehicle_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    capacity_units: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    current_location: Mapped[str] = mapped_column(String(180), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    availability_status: Mapped[str] = mapped_column(String(30), default="available", nullable=False, index=True)
    assigned_warehouse_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("warehouses.id", ondelete="SET NULL"), nullable=True, index=True
    )
    current_delivery_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    delivery_status: Mapped[str] = mapped_column(String(40), default="idle", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    assigned_warehouse: Mapped[Optional["Warehouse"]] = relationship("Warehouse", back_populates="vehicles")
    delivery_orders: Mapped[list["DeliveryOrder"]] = relationship("DeliveryOrder", back_populates="vehicle")
    history: Mapped[list["VehicleHistory"]] = relationship(
        "VehicleHistory", back_populates="vehicle", cascade="all, delete-orphan"
    )


class VehicleHistory(Base):
    __tablename__ = "vehicle_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    delivery_order_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    location_name: Mapped[str] = mapped_column(String(180), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="history")


class DeliveryOrder(Base):
    __tablename__ = "delivery_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    emergency_request_id: Mapped[int] = mapped_column(
        ForeignKey("emergency_requests.id", ondelete="CASCADE"), nullable=False, index=True
    )
    warehouse_id: Mapped[int] = mapped_column(
        ForeignKey("warehouses.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    vehicle_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("vehicles.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(40), default="pending_approval", nullable=False, index=True)
    proposed_by_agent: Mapped[str] = mapped_column(String(80), default="Central Orchestrator", nullable=False)
    approved_by_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    route_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    distance_km: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    emergency_request: Mapped["EmergencyRequest"] = relationship(
        "EmergencyRequest", back_populates="delivery_orders"
    )
    warehouse: Mapped["Warehouse"] = relationship("Warehouse")
    vehicle: Mapped[Optional["Vehicle"]] = relationship("Vehicle", back_populates="delivery_orders")
    items: Mapped[list["DeliveryItem"]] = relationship(
        "DeliveryItem", back_populates="delivery_order", cascade="all, delete-orphan"
    )


class DeliveryItem(Base):
    __tablename__ = "delivery_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    delivery_order_id: Mapped[int] = mapped_column(
        ForeignKey("delivery_orders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    inventory_item_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_items.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(60), nullable=False)
    quantity_requested: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quantity_allocated: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quantity_delivered: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    delivery_order: Mapped["DeliveryOrder"] = relationship("DeliveryOrder", back_populates="items")
