from typing import Any

from sqlalchemy.orm import joinedload

from app.agents.base import AgentContext, AgentOutput, BaseAgent
from app.models.emergency import EmergencyRequest
from app.models.inventory import Warehouse
from app.services.route_service import haversine_km


class ResourceIntelligenceAgent(BaseAgent):
    name = "Resource Intelligence"
    next_agent = "Fleet Intelligence"

    def run(self, ctx: AgentContext) -> AgentOutput:
        emergency = ctx.db.query(EmergencyRequest).filter(EmergencyRequest.id == ctx.emergency_id).first()
        analysis = ctx.shared_state.get("emergency_analysis", {})
        requirements: dict[str, int] = analysis.get("required_supplies", {})

        warehouses = (
            ctx.db.query(Warehouse)
            .options(joinedload(Warehouse.inventory_items))
            .filter(Warehouse.operational_status == "operational")
            .all()
        )
        if not warehouses:
            raise ValueError("No operational warehouses available for resource allocation")

        best_score = -1.0
        best_warehouse = warehouses[0]
        best_allocations: list[dict[str, Any]] = []
        best_shortages: list[dict[str, Any]] = []

        for wh in warehouses:
            dist_km = haversine_km(wh.latitude, wh.longitude, emergency.latitude, emergency.longitude)
            item_by_cat = {it.category: it for it in wh.inventory_items}
            allocs = []
            shortages = []
            total_req = sum(requirements.values()) or 1
            total_alloc = 0

            for cat, req_qty in requirements.items():
                inv = item_by_cat.get(cat)
                avail = inv.available_quantity if inv else 0
                alloc_qty = min(req_qty, avail)
                total_alloc += alloc_qty
                if inv and alloc_qty > 0:
                    allocs.append(
                        {
                            "inventory_item_id": inv.id,
                            "category": cat,
                            "item_name": inv.item_name,
                            "requested": req_qty,
                            "allocated": alloc_qty,
                            "available_before": avail,
                        }
                    )
                if alloc_qty < req_qty:
                    shortages.append(
                        {
                            "category": cat,
                            "requested": req_qty,
                            "available": avail,
                            "shortfall": req_qty - alloc_qty,
                        }
                    )

            fulfillment_ratio = total_alloc / total_req
            # Prefer highest stock fulfillment, penalized gently by distance
            score = (fulfillment_ratio * 100.0) - (dist_km * 0.45)
            if score > best_score:
                best_score = score
                best_warehouse = wh
                best_allocations = allocs
                best_shortages = shortages

        total_units = sum(a["allocated"] for a in best_allocations)
        payload = {
            "selected_warehouse_id": best_warehouse.id,
            "warehouse_code": best_warehouse.code,
            "warehouse_name": best_warehouse.name,
            "warehouse_lat": best_warehouse.latitude,
            "warehouse_lon": best_warehouse.longitude,
            "allocations": best_allocations,
            "shortages": best_shortages,
            "total_allocated_units": total_units,
            "stock_limit_enforced": True,
        }
        ctx.shared_state["resource_plan"] = payload

        rationale = (
            f"Selected {best_warehouse.name} ({best_warehouse.code}) supplying {total_units} total units "
            f"across {len(best_allocations)} categories within verified stock limits"
            + (f"; detected {len(best_shortages)} partial shortages." if best_shortages else " with zero shortages.")
        )
        return AgentOutput(
            sender_agent=self.name,
            recipient_agent=self.next_agent,
            payload=payload,
            rationale=rationale,
        )
