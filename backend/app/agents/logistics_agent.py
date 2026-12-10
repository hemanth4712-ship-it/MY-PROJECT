from app.agents.base import AgentContext, AgentOutput, BaseAgent


class LogisticsCoordinatorAgent(BaseAgent):
    name = "Logistics Coordinator"
    next_agent = "Central Orchestrator"

    def run(self, ctx: AgentContext) -> AgentOutput:
        em = ctx.shared_state.get("emergency_analysis", {})
        res = ctx.shared_state.get("resource_plan", {})
        flt = ctx.shared_state.get("fleet_plan", {})
        rte = ctx.shared_state.get("route_plan", {})

        is_complete = (
            len(res.get("shortages", [])) == 0
            and flt.get("vehicle_id") is not None
            and flt.get("capacity_sufficient", False)
        )

        proposal = {
            "emergency_request_id": ctx.emergency_id,
            "warehouse_id": res.get("selected_warehouse_id"),
            "warehouse_name": res.get("warehouse_name"),
            "vehicle_id": flt.get("vehicle_id"),
            "vehicle_code": flt.get("vehicle_code"),
            "allocations": res.get("allocations", []),
            "shortages": res.get("shortages", []),
            "distance_km": rte.get("distance_km", 0.0),
            "estimated_minutes": rte.get("estimated_minutes", 0),
            "is_complete_fulfillment": is_complete,
            "recommended_priority": em.get("recommended_priority", "high"),
            "requires_human_approval": True,
        }
        ctx.shared_state["logistics_proposal"] = proposal

        rationale = (
            f"Compiled delivery proposal from {res.get('warehouse_code')} via {flt.get('vehicle_code') or 'UNASSIGNED'} "
            f"({rte.get('distance_km', 0)} km). Fulfillment complete: {is_complete}. Queued for Central Orchestrator validation."
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=proposal,
            rationale=rationale,
        )
