import csv
import io
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.models import (
    AgentExecution,
    AgentMessage,
    DeliveryOrder,
    EmergencyRequest,
    InventoryItem,
    Notification,
    Vehicle,
    Warehouse,
)


def get_overview_kpis(db: Session) -> dict[str, Any]:
    emergencies = db.query(EmergencyRequest).all()
    deliveries = db.query(DeliveryOrder).all()
    warehouses = db.query(Warehouse).all()
    items = db.query(InventoryItem).all()
    vehicles = db.query(Vehicle).all()

    return {
        "total_emergencies": len(emergencies),
        "critical_emergencies": sum(1 for e in emergencies if e.priority == "critical" and e.status != "resolved"),
        "pending_approvals": sum(1 for d in deliveries if d.status == "pending_approval"),
        "active_deliveries": sum(1 for d in deliveries if d.status in {"approved", "in_transit"}),
        "available_warehouses": sum(1 for w in warehouses if w.operational_status == "operational"),
        "total_available_supplies": sum(i.available_quantity for i in items),
        "available_vehicles": sum(1 for v in vehicles if v.availability_status == "available"),
        "completed_deliveries": sum(1 for d in deliveries if d.status == "delivered"),
    }


def get_charts_data(db: Session) -> dict[str, Any]:
    emergencies = db.query(EmergencyRequest).all()
    items = db.query(InventoryItem).all()
    vehicles = db.query(Vehicle).all()
    deliveries = db.query(DeliveryOrder).all()
    executions = db.query(AgentExecution).order_by(AgentExecution.id.desc()).limit(25).all()
    messages = db.query(AgentMessage).all()

    # 1. Emergency breakdown by category & priority
    cat_counts: dict[str, dict[str, int]] = defaultdict(lambda: {"critical": 0, "high": 0, "medium": 0, "low": 0, "total": 0})
    for e in emergencies:
        cat_counts[e.disaster_category][e.priority] = cat_counts[e.disaster_category].get(e.priority, 0) + 1
        cat_counts[e.disaster_category]["total"] += 1
    emergency_trends = [{"category": k, **v} for k, v in sorted(cat_counts.items())]

    # 2. Supply distribution across 6 categories
    supply_agg: dict[str, dict[str, int]] = defaultdict(lambda: {"available": 0, "reserved": 0, "total": 0})
    for it in items:
        supply_agg[it.category]["available"] += it.available_quantity
        supply_agg[it.category]["reserved"] += it.reserved_quantity
        supply_agg[it.category]["total"] += it.stock_quantity
    supply_distribution = [
        {"category": k.replace("_", " ").title(), "key": k, **v}
        for k, v in sorted(supply_agg.items())
    ]

    # 3. Vehicle utilization by status
    veh_status_counts: dict[str, int] = defaultdict(int)
    for v in vehicles:
        veh_status_counts[v.availability_status] += 1
    vehicle_utilization = [{"status": k.replace("_", " ").title(), "count": v} for k, v in sorted(veh_status_counts.items())]

    # 4. Delivery status breakdown
    del_status_counts: dict[str, int] = defaultdict(int)
    for d in deliveries:
        del_status_counts[d.status] += 1
    delivery_performance = [
        {"status": k.replace("_", " ").title(), "count": v} for k, v in sorted(del_status_counts.items())
    ]

    # 5. Agent execution latency & reliability
    agent_stats: dict[str, dict[str, Any]] = defaultdict(lambda: {"calls": 0, "total_ms": 0, "retries": 0})
    for m in messages:
        agent_stats[m.sender_agent]["calls"] += 1
        agent_stats[m.sender_agent]["total_ms"] += m.duration_ms
        if m.status == "retried":
            agent_stats[m.sender_agent]["retries"] += 1
    agent_performance = [
        {
            "agent": name,
            "calls": stats["calls"],
            "avg_ms": round(stats["total_ms"] / max(1, stats["calls"]), 1),
            "retries": stats["retries"],
        }
        for name, stats in sorted(agent_stats.items())
    ]

    # 6. Recent activities & alerts
    recent_alerts = db.query(Notification).order_by(Notification.id.desc()).limit(6).all()
    recent_executions = [
        {
            "execution_uuid": ex.execution_uuid,
            "status": ex.status,
            "summary": ex.summary,
            "trigger_source": ex.trigger_source,
            "started_at": ex.started_at.isoformat(),
        }
        for ex in executions[:6]
    ]

    return {
        "kpis": get_overview_kpis(db),
        "emergency_trends": emergency_trends,
        "supply_distribution": supply_distribution,
        "vehicle_utilization": vehicle_utilization,
        "delivery_performance": delivery_performance,
        "agent_performance": agent_performance,
        "recent_executions": recent_executions,
        "recent_alerts": [
            {
                "id": a.id,
                "title": a.title,
                "message": a.message,
                "severity": a.severity,
                "category": a.category,
                "created_at": a.created_at.isoformat(),
            }
            for a in recent_alerts
        ],
    }


def export_operations_csv(db: Session) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["RESQ AI Operational Report", datetime.now(timezone.utc).isoformat()])
    writer.writerow([])

    writer.writerow(["--- EMERGENCY REQUESTS ---"])
    writer.writerow(["Code", "Title", "Category", "Priority", "Status", "Location", "Affected", "Food", "Water", "Medicine", "Simulated"])
    for e in db.query(EmergencyRequest).order_by(EmergencyRequest.id.asc()).all():
        writer.writerow([
            e.request_code,
            e.title,
            e.disaster_category,
            e.priority,
            e.status,
            e.location_name,
            e.affected_people,
            e.food_required,
            e.water_required,
            e.medicine_required,
            e.is_simulated,
        ])

    writer.writerow([])
    writer.writerow(["--- WAREHOUSE INVENTORY ---"])
    writer.writerow(["Warehouse ID", "Category", "Item", "Stock", "Reserved", "Available", "Threshold"])
    for it in db.query(InventoryItem).order_by(InventoryItem.warehouse_id.asc(), InventoryItem.category.asc()).all():
        writer.writerow([
            it.warehouse_id,
            it.category,
            it.item_name,
            it.stock_quantity,
            it.reserved_quantity,
            it.available_quantity,
            it.reorder_threshold,
        ])

    writer.writerow([])
    writer.writerow(["--- DELIVERY ORDERS ---"])
    writer.writerow(["Order Code", "Emergency ID", "Warehouse ID", "Vehicle ID", "Status", "Distance (km)", "Progress (%)", "Simulated"])
    for d in db.query(DeliveryOrder).order_by(DeliveryOrder.id.asc()).all():
        writer.writerow([
            d.order_code,
            d.emergency_request_id,
            d.warehouse_id,
            d.vehicle_id,
            d.status,
            d.distance_km,
            d.progress_percent,
            d.is_simulated,
        ])

    return output.getvalue()


def export_operations_pdf(db: Session) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="RESQ AI Operational Report")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("RESQ AI — Disaster Response Operational Report", styles["Title"]))
    story.append(
        Paragraph(
            f"Generated UTC: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} | Decision-Support & Simulation Summary",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 14))

    kpis = get_overview_kpis(db)
    kpi_rows = [
        ["Metric", "Value", "Metric", "Value"],
        ["Total Emergencies", str(kpis["total_emergencies"]), "Available Warehouses", str(kpis["available_warehouses"])],
        ["Critical Requests", str(kpis["critical_emergencies"]), "Total Available Supplies", str(kpis["total_available_supplies"])],
        ["Pending Approvals", str(kpis["pending_approvals"]), "Available Vehicles", str(kpis["available_vehicles"])],
        ["Active Deliveries", str(kpis["active_deliveries"]), "Completed Deliveries", str(kpis["completed_deliveries"])],
    ]
    kpi_table = Table(kpi_rows, colWidths=[140, 90, 150, 90])
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94a3b8")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(kpi_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("Active & Recorded Emergency Requests", styles["Heading2"]))
    em_rows = [["Code", "Title", "Priority", "Status", "Affected", "Location"]]
    for e in db.query(EmergencyRequest).order_by(EmergencyRequest.id.desc()).limit(15).all():
        em_rows.append([e.request_code, e.title[:28], e.priority.upper(), e.status, str(e.affected_people), e.location_name[:24]])
    em_table = Table(em_rows, colWidths=[65, 130, 60, 80, 55, 110])
    em_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(em_table)

    doc.build(story)
    return buffer.getvalue()
