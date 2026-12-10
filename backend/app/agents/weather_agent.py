from app.agents.base import AgentContext, AgentOutput, BaseAgent
from app.models.emergency import EmergencyRequest
from app.services.weather_service import fetch_weather_assessment


class WeatherIntelligenceAgent(BaseAgent):
    name = "Weather Intelligence"
    next_agent = "Emergency Analyst"

    def run(self, ctx: AgentContext) -> AgentOutput:
        emergency = ctx.db.query(EmergencyRequest).filter(EmergencyRequest.id == ctx.emergency_id).first()
        if not emergency:
            raise ValueError(f"EmergencyRequest {ctx.emergency_id} not found")

        assessment = fetch_weather_assessment(
            ctx.db,
            latitude=emergency.latitude,
            longitude=emergency.longitude,
            location_name=emergency.location_name,
            scenario_override=ctx.scenario_weather,
            emit_alert=True,
        )
        ctx.shared_state["weather"] = assessment
        rationale = (
            f"Weather risk assessed as {assessment['risk_level'].upper()} at {emergency.location_name} "
            f"(Rain: {assessment['rainfall_mm_hr']} mm/hr, Wind: {assessment['wind_kph']} km/h, "
            f"Source: {assessment['provenance']})."
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=assessment,
            rationale=rationale,
        )
