import math
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.system import RoadClosure

SAFETY_DISCLAIMER = (
    "Route intelligence is decision-support only. AI cannot guarantee physical road safety; "
    "field teams must verify bridge clearances, flood depth, and local advisories prior to movement."
)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def _point_near_segment(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> tuple[float, float, float]:
    """Return minimum distance in km from point (px, py) to segment A-B and closest point."""
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return haversine_km(px, py, ax, ay), ax, ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    cx, cy = ax + t * dx, ay + t * dy
    return haversine_km(px, py, cx, cy), cx, cy


def compute_route(
    db: Session,
    *,
    origin_lat: float,
    origin_lon: float,
    dest_lat: float,
    dest_lon: float,
    try_external_osrm: bool = False,
) -> dict[str, Any]:
    """Compute primary & alternative route waypoints accounting for active road closures."""
    active_closures = db.query(RoadClosure).filter(RoadClosure.is_active.is_(True)).all()

    avoided: list[dict[str, Any]] = []
    waypoints: list[list[float]] = [[origin_lat, origin_lon]]

    for closure in active_closures:
        dist_km, cx, cy = _point_near_segment(
            closure.latitude, closure.longitude, origin_lat, origin_lon, dest_lat, dest_lon
        )
        if dist_km <= closure.radius_km + 1.0:
            # Generate perpendicular detour waypoint outside the closure radius
            vx = dest_lat - origin_lat
            vy = dest_lon - origin_lon
            norm = math.hypot(vx, vy) or 1e-6
            # Perpendicular vector (~0.025 deg ~ 2.7km per unit)
            offset_deg = max(0.025, (closure.radius_km + 1.4) / 111.0)
            px = -vy / norm
            py = vx / norm
            detour_lat = round(cx + px * offset_deg, 5)
            detour_lon = round(cy + py * offset_deg, 5)
            waypoints.append([detour_lat, detour_lon])
            avoided.append(
                {
                    "id": closure.id,
                    "name": closure.name,
                    "severity": closure.severity,
                    "reason": closure.reason,
                }
            )

    # Smooth intermediate waypoint when path is direct
    if len(waypoints) == 1:
        mid_lat = round((origin_lat + dest_lat) / 2.0 + 0.004, 5)
        mid_lon = round((origin_lon + dest_lon) / 2.0 - 0.004, 5)
        waypoints.append([mid_lat, mid_lon])

    waypoints.append([dest_lat, dest_lon])

    provenance = "Deterministic Road-Corridor Model (Verified DB Closures)"
    total_km = 0.0
    for i in range(len(waypoints) - 1):
        total_km += haversine_km(waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1])
    # Road winding factor (1.24x crow-flies)
    road_km = round(total_km * 1.24, 2)
    est_minutes = max(8, int(round((road_km / 38.0) * 60)))

    # Optional external OSRM lookup when explicitly requested & no detour conflict
    if try_external_osrm and not avoided:
        settings = get_settings()
        try:
            url = (
                f"{settings.osrm_base_url.rstrip('/')}/route/v1/driving/"
                f"{origin_lon},{origin_lat};{dest_lon},{dest_lat}?overview=full&geometries=geojson"
            )
            with httpx.Client(timeout=3.0) as client:
                resp = client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    routes = data.get("routes") or []
                    if routes:
                        coords = routes[0]["geometry"]["coordinates"]
                        waypoints = [[round(c[1], 5), round(c[0], 5)] for c in coords[:: max(1, len(coords) // 18)]]
                        if waypoints[-1] != [dest_lat, dest_lon]:
                            waypoints.append([dest_lat, dest_lon])
                        road_km = round(routes[0]["distance"] / 1000.0, 2)
                        est_minutes = max(5, int(round(routes[0]["duration"] / 60.0)))
                        provenance = "External OSRM Road Network Feed"
        except Exception:
            pass

    return {
        "waypoints": waypoints,
        "distance_km": road_km,
        "estimated_minutes": est_minutes,
        "closures_avoided": avoided,
        "alternative_route_used": len(avoided) > 0,
        "provenance": provenance,
        "safety_disclaimer": SAFETY_DISCLAIMER,
    }
