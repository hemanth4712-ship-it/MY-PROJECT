from app.agents.base import AgentContext, AgentOutput, BaseAgent
from app.models.emergency import EmergencyRequest


class EmergencyAnalystAgent(BaseAgent):
    name = "Emergency Analyst"
    next_agent = "Resource Intelligence"

    def run(self, ctx: AgentContext) -> AgentOutput:
        emergency = ctx.db.query(EmergencyRequest).filter(EmergencyRequest.id == ctx.emergency_id).first()
        if not emergency:
            raise ValueError(f"EmergencyRequest {ctx.emergency_id} not found")

        weather = ctx.shared_state.get("weather", {})
        weather_risk = weather.get("risk_level", "moderate")

        # Calculate recommended minimum quantities if omitted or supplement by affected population
        people = max(1, emergency.affected_people)
        food_needed = emergency.food_required if emergency.food_required > 0 else int(people * 0.8)
        water_needed = emergency.water_required if emergency.water_required > 0 else int(people * 1.1)
        med_needed = emergency.medicine_required if emergency.medicine_required > 0 else max(25, int(people * 0.25))
        first_aid_needed = max(20, int(people * 0.15))
        blankets_needed = max(25, int(people * 0.35))
        hygiene_needed = max(20, int(people * 0.25))

        severity_score = 0
        if people >= 400:
            severity_score += 45
        elif people >= 200:
            severity_score += 30
        else:
            severity_score += 15

        if emergency.disaster_category in {"earthquake", "cyclone", "flood"}:
            severity_score += 25
        if weather_risk == "critical":
            severity_score += 25
        elif weather_risk == "high":
            severity_score += 15

        if severity_score >= 70:
            rec_priority = "critical"
        elif severity_score >= 50:
            rec_priority = "high"
        elif severity_score >= 30:
            rec_priority = "medium"
        else:
            rec_priority = "low"

        requirements = {
            "food_packages": food_needed,
            "drinking_water": water_needed,
            "medicines": med_needed,
            "first_aid_kits": first_aid_needed,
            "blankets": blankets_needed,
            "hygiene_kits": hygiene_needed,
        }

        payload = {
            "emergency_id": emergency.id,
            "request_code": emergency.request_code,
            "affected_people": emergency.affected_people,
            "disaster_category": emergency.disaster_category,
            "recommended_priority": rec_priority,
            "severity_score": severity_score,
            "required_supplies": requirements,
            "weather_risk_factor": weather_risk,
        }
        ctx.shared_state["emergency_analysis"] = payload

        rationale = (
            f"Recommended {rec_priority.upper()} priority (score {severity_score}/100) for {emergency.affected_people} "
            f"affected residents under {emergency.disaster_category} + {weather_risk} weather risk. "
            f"Primary demand: {food_needed} food, {water_needed} water, {med_needed} medicine."
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=payload,
            rationale=rationale,
        )
