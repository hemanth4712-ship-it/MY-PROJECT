from app.agents.base import AgentContext, AgentOutput, BaseAgent
from app.models.emergency import EmergencyRequest
from app.services.route_service import compute_route


class RouteIntelligenceAgent(BaseAgent):
    name = "Route Intelligence"
    next_agent = "Logistics Coordinator"

    def run(self, ctx: AgentContext) -> AgentOutput:
        emergency = ctx.db.query(EmergencyRequest).filter(EmergencyRequest.id == ctx.emergency_id).first()
        res_plan = ctx.shared_state.get("resource_plan", {})
        origin_lat = float(res_plan.get("warehouse_lat", emergency.latitude))
        origin_lon = float(res_plan.get("warehouse_lon", emergency.longitude))

        route_info = compute_route(
            ctx.db,
            origin_lat=origin_lat,
            origin_lon=origin_lon,
            dest_lat=emergency.latitude,
            dest_lon=emergency.longitude,
            try_external_osrm=not ctx.is_simulated,
        )
        ctx.shared_state["route_plan"] = route_info

        avoided_names = [c["name"] for c in route_info.get("closures_avoided", [])]
        rationale = (
            f"Computed {route_info['distance_km']} km corridor (ETA {route_info['estimated_minutes']} min). "
            + (
                f"Alternative detour routed around closures: {', '.join(avoided_names)}."
                if avoided_names
                else "No active road closures intersecting direct corridor."
            )
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=route_info,
            rationale=rationale,
        )
