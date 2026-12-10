from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class AgentMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    execution_id: int
    message_uuid: str
    step_index: int
    sender_agent: str
    recipient_agent: str
    status: str
    payload_json: dict[str, Any]
    rationale: str
    duration_ms: int
    created_at: datetime


class AgentExecutionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    execution_uuid: str
    emergency_request_id: Optional[int]
    simulation_session_id: Optional[int]
    trigger_source: str
    status: str
    summary: str
    unified_plan_json: dict[str, Any]
    retry_count: int
    started_at: datetime
    completed_at: Optional[datetime]
    messages: list[AgentMessageOut] = []


class RouteRequest(BaseModel):
    origin_lat: float = Field(ge=-90.0, le=90.0)
    origin_lon: float = Field(ge=-180.0, le=180.0)
    dest_lat: float = Field(ge=-90.0, le=90.0)
    dest_lon: float = Field(ge=-180.0, le=180.0)


class RoadClosureCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    radius_km: float = Field(gt=0.1, le=50.0, default=2.5)
    severity: str = Field(default="blocked", pattern="^(blocked|restricted|flooded)$")
    reason: str = Field(min_length=2, max_length=255)


class RoadClosureOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    latitude: float
    longitude: float
    radius_km: float
    severity: str
    reason: str
    is_active: bool
    is_simulated: bool
    created_at: datetime


class SimulationStartRequest(BaseModel):
    scenario_key: str = Field(pattern="^(flood|earthquake|cyclone)$")


class SimulationSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_code: str
    scenario_key: str
    scenario_name: str
    disaster_event_id: Optional[int]
    status: str
    current_step: int
    state_json: dict[str, Any]
    report_json: dict[str, Any]
    started_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]


class AssistantChatMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=4000)


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[AssistantChatMessage] = []


class AssistantChatResponse(BaseModel):
    reply: str
    used_tools: list[str]
    provider: str
    data_citations: dict[str, Any]


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    message: str
    severity: str
    category: str
    is_read: bool
    link_path: Optional[str]
    created_at: datetime


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_email: str
    action: str
    resource_type: str
    resource_id: Optional[str]
    details_json: dict[str, Any]
    ip_address: str
    created_at: datetime
