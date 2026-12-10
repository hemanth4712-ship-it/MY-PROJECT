from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EmergencyCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    disaster_category: str = Field(
        pattern="^(flood|earthquake|cyclone|heavy_rainfall|landslide|other)$"
    )
    location_name: str = Field(min_length=2, max_length=200)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    affected_people: int = Field(ge=0, le=10_000_000)
    food_required: int = Field(ge=0, le=1_000_000)
    water_required: int = Field(ge=0, le=1_000_000)
    medicine_required: int = Field(ge=0, le=1_000_000)
    description: str = ""
    image_url: Optional[str] = None
    priority: str = Field(default="high", pattern="^(critical|high|medium|low)$")


class EmergencyUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    disaster_category: Optional[str] = Field(
        default=None, pattern="^(flood|earthquake|cyclone|heavy_rainfall|landslide|other)$"
    )
    location_name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    affected_people: Optional[int] = Field(default=None, ge=0)
    food_required: Optional[int] = Field(default=None, ge=0)
    water_required: Optional[int] = Field(default=None, ge=0)
    medicine_required: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = None
    image_url: Optional[str] = None
    status: Optional[str] = Field(
        default=None, pattern="^(open|analyzing|awaiting_approval|dispatched|resolved|cancelled)$"
    )
    priority: Optional[str] = Field(default=None, pattern="^(critical|high|medium|low)$")


class EmergencyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    request_code: str
    title: str
    disaster_category: str
    disaster_event_id: Optional[int]
    location_name: str
    latitude: float
    longitude: float
    affected_people: int
    food_required: int
    water_required: int
    medicine_required: int
    description: str
    image_url: Optional[str]
    status: str
    priority: str
    ai_rationale: str
    is_simulated: bool
    created_at: datetime
    updated_at: datetime
