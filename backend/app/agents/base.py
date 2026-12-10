import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

from sqlalchemy.orm import Session


@dataclass
class AgentContext:
    db: Session
    execution_id: int
    emergency_id: int
    is_simulated: bool = False
    scenario_weather: Optional[dict[str, Any]] = None
    shared_state: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentOutput:
    sender_agent: str
    recipient_agent: str
    payload: dict[str, Any]
    rationale: str
    status: str = "success"
    duration_ms: int = 0


class BaseAgent:
    name: str = "BaseAgent"
    next_agent: str = "Central Orchestrator"
    max_retries: int = 2

    def run(self, ctx: AgentContext) -> AgentOutput:
        raise NotImplementedError

    def execute_with_retry(self, ctx: AgentContext) -> tuple[AgentOutput, int]:
        attempts = 0
        last_error: Optional[Exception] = None
        while attempts <= self.max_retries:
            t0 = time.perf_counter()
            try:
                out = self.run(ctx)
                out.duration_ms = max(1, int((time.perf_counter() - t0) * 1000))
                if attempts > 0:
                    out.status = "retried"
                return out, attempts
            except Exception as exc:
                last_error = exc
                attempts += 1

        return (
            AgentOutput(
                sender_agent=self.name,
                recipient_agent=self.next_agent,
                payload={"error": str(last_error), "message_uuid": str(uuid.uuid4())},
                rationale=f"Agent failed after {self.max_retries} retries: {last_error}",
                status="failed",
                duration_ms=1,
            ),
            attempts,
        )
