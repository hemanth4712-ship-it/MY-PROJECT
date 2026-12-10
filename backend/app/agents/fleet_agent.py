from app.agents.base import AgentContext, AgentOutput, BaseAgent
from app.models.emergency import EmergencyRequest
from app.models.logistics import Vehicle
from app.services.route_service import haversine_km


class FleetIntelligenceAgent(BaseAgent):
    name = "Fleet Intelligence"
    next_agent = "Route Intelligence"

    def run(self, ctx: AgentContext) -> AgentOutput:
        emergency = ctx.db.query(EmergencyRequest).filter(EmergencyRequest.id == ctx.emergency_id).first()
        res_plan = ctx.shared_state.get("resource_plan", {})
        wh_id = res_plan.get("selected_warehouse_id")
        wh_lat = float(res_plan.get("warehouse_lat", emergency.latitude))
        wh_lon = float(res_plan.get("warehouse_lon", emergency.longitude))
        cargo_units = int(res_plan.get("total_allocated_units", 0))

        available_vehicles = (
            ctx.db.query(Vehicle).filter(Vehicle.availability_status == "available").all()
        )
        if not available_vehicles:
            payload = {
                "vehicle_id": None,
                "vehicle_code": None,
                "capacity_sufficient": False,
                "cargo_units": cargo_units,
                "reason": "No available vehicles currently in fleet pool",
            }
            ctx.shared_state["fleet_plan"] = payload
            return AgentOutput(
                sender_agent=self.name,
                recipient_agent=self.next_agent,
                payload=payload,
                rationale="Warning: No available vehicles in fleet; human reallocation or staged dispatch needed.",
                status="warning",
            )

        def _score(v: Vehicle) -> tuple[int, int, float]:
            same_wh = 0 if v.assigned_warehouse_id == wh_id else 1
            fits = 0 if v.capacity_units >= cargo_units else 1
            # Prefer flood-capable vehicles during flood if capacity fits
            terrain_bonus = 0
            if emergency.disaster_category == "flood" and v.vehicle_type in {"boat", "water_tanker", "cargo_truck"}:
                terrain_bonus = -1
            dist = haversine_km(v.latitude, v.longitude, wh_lat, wh_lon)
            return (fits, same_wh, terrain_bonus + dist * 0.1 - v.capacity_units * 0.001)

        chosen = sorted(available_vehicles, key=_score)[0]
        capacity_ok = chosen.capacity_units >= cargo_units

        payload = {
            "vehicle_id": chosen.id,
            "vehicle_code": chosen.vehicle_code,
            "vehicle_name": chosen.name,
            "vehicle_type": chosen.vehicle_type,
            "capacity_units": chosen.capacity_units,
            "cargo_units": cargo_units,
            "capacity_sufficient": capacity_ok,
            "stationed_at_selected_warehouse": chosen.assigned_warehouse_id == wh_id,
        }
        ctx.shared_state["fleet_plan"] = payload

        rationale = (
            f"Assigned {chosen.vehicle_code} ({chosen.name}, capacity {chosen.capacity_units} units) "
            f"for {cargo_units} cargo units"
            + (" (capacity verified)." if capacity_ok else " (cargo exceeds single-trip capacity; orchestrator will cap load).")
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=payload,
            rationale=rationale,
            status="success" if capacity_ok else "warning",
        )
