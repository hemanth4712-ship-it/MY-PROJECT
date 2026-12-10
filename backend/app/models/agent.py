from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    execution_uuid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    emergency_request_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("emergency_requests.id", ondelete="SET NULL"), nullable=True, index=True
    )
    simulation_session_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("simulation_sessions.id", ondelete="SET NULL"), nullable=True, index=True
    )
    trigger_source: Mapped[str] = mapped_column(String(50), default="manual", nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="running", nullable=False, index=True)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    unified_plan_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    emergency_request: Mapped[Optional["EmergencyRequest"]] = relationship(
        "EmergencyRequest", back_populates="agent_executions"
    )
    messages: Mapped[list["AgentMessage"]] = relationship(
        "AgentMessage", back_populates="execution", cascade="all, delete-orphan", order_by="AgentMessage.step_index"
    )


class AgentMessage(Base):
    __tablename__ = "agent_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    execution_id: Mapped[int] = mapped_column(
        ForeignKey("agent_executions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    message_uuid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    step_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sender_agent: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    recipient_agent: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="success", nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, default="", nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    execution: Mapped["AgentExecution"] = relationship("AgentExecution", back_populates="messages")
