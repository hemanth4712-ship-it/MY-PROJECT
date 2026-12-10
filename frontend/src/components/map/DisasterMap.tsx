import L from "leaflet";
import { useEffect, useRef } from "react";
import type { DeliveryOrder, EmergencyRequest, RoadClosure, RoutePlan, Vehicle, Warehouse } from "../../types";

interface DisasterMapProps {
  emergencies?: EmergencyRequest[];
  warehouses?: Warehouse[];
  vehicles?: Vehicle[];
  closures?: RoadClosure[];
  deliveries?: DeliveryOrder[];
  customRoute?: RoutePlan | null;
  layers?: {
    emergencies?: boolean;
    warehouses?: boolean;
    vehicles?: boolean;
    closures?: boolean;
    routes?: boolean;
  };
  heightClass?: string;
}

function makeDotIcon(color: string, ring: string, label: string) {
  return L.divIcon({
    className: "resq-map-marker",
    html: `<div style="display:flex;align-items:center;gap:4px;">
      <span style="width:14px;height:14px;border-radius:9999px;background:${color};border:2px solid ${ring};box-shadow:0 0 12px ${color};display:inline-block;"></span>
      <span style="background:rgba(5,8,20,0.86);color:#e2e8f0;font-size:10px;padding:1px 5px;border-radius:4px;border:1px solid ${ring};white-space:nowrap;">${label}</span>
    </div>`,
    iconSize: [120, 20],
    iconAnchor: [7, 10],
  });
}

export function DisasterMap({
  emergencies = [],
  warehouses = [],
  vehicles = [],
  closures = [],
  deliveries = [],
  customRoute = null,
  layers = { emergencies: true, warehouses: true, vehicles: true, closures: true, routes: true },
  heightClass = "h-[480px]",
}: DisasterMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current, {
      center: [13.03, 80.2],
      zoom: 11,
      zoomControl: true,
    });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(map);
    layerGroupRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
    };
  }, []);

  useEffect(() => {
    const group = layerGroupRef.current;
    const map = mapRef.current;
    if (!group || !map) return;
    group.clearLayers();

    if (layers.warehouses) {
      warehouses.forEach((wh) => {
        L.marker([wh.latitude, wh.longitude], {
          icon: makeDotIcon("#06b6d4", "#67e8f9", wh.code),
        })
          .bindPopup(
            `<strong>${wh.name} (${wh.code})</strong><br/>Status: ${wh.operational_status}<br/>Available Stock: ${wh.total_available} units<br/><em>Provenance: Verified DB</em>`
          )
          .addTo(group);
      });
    }

    if (layers.emergencies) {
      emergencies.forEach((em) => {
        const color = em.priority === "critical" ? "#ef4444" : "#f97316";
        const tag = em.is_simulated ? `${em.request_code} [SIM]` : em.request_code;
        L.marker([em.latitude, em.longitude], {
          icon: makeDotIcon(color, "#fed7aa", tag),
        })
          .bindPopup(
            `<strong>${em.title}</strong><br/>Code: ${em.request_code}<br/>Priority: ${em.priority.toUpperCase()} | Affected: ${em.affected_people}<br/><em>${
              em.is_simulated ? "Provenance: Simulated Scenario" : "Provenance: Verified DB Request"
            }</em>`
          )
          .addTo(group);
      });
    }

    if (layers.vehicles) {
      vehicles.forEach((v) => {
        L.marker([v.latitude, v.longitude], {
          icon: makeDotIcon("#3b82f6", "#93c5fd", v.vehicle_code),
        })
          .bindPopup(
            `<strong>${v.name} (${v.vehicle_code})</strong><br/>Type: ${v.vehicle_type} | Cap: ${v.capacity_units}<br/>Status: ${v.availability_status} (${v.delivery_status})`
          )
          .addTo(group);
      });
    }

    if (layers.closures) {
      closures
        .filter((c) => c.is_active)
        .forEach((c) => {
          L.circle([c.latitude, c.longitude], {
            radius: c.radius_km * 1000,
            color: "#ef4444",
            fillColor: "#ef4444",
            fillOpacity: 0.22,
            weight: 1.5,
          })
            .bindPopup(
              `<strong>Road Closure: ${c.name}</strong><br/>Severity: ${c.severity}<br/>Reason: ${c.reason}<br/><em>${
                c.is_simulated ? "Simulated Hazard" : "Reported Closure"
              }</em>`
            )
            .addTo(group);
        });
    }

    if (layers.routes) {
      deliveries.forEach((d) => {
        const pts = d.route_json?.waypoints;
        if (pts && pts.length >= 2) {
          L.polyline(pts, {
            color: d.status === "delivered" ? "#10b981" : d.status === "in_transit" ? "#06b6d4" : "#f97316",
            weight: 3.5,
            dashArray: d.status === "pending_approval" ? "6 6" : undefined,
          })
            .bindPopup(
              `<strong>Route: ${d.order_code}</strong><br/>Status: ${d.status} (${d.progress_percent}%)<br/>Distance: ${d.distance_km} km | ETA: ${d.estimated_minutes} min<br/><em>${
                d.route_json?.provenance || "Route Model"
              }</em>`
            )
            .addTo(group);
        }
      });

      if (customRoute?.waypoints?.length) {
        L.polyline(customRoute.waypoints, {
          color: "#22d3ee",
          weight: 4.5,
        })
          .bindPopup(
            `<strong>Recommended Route</strong><br/>Distance: ${customRoute.distance_km} km | ETA: ${customRoute.estimated_minutes} min<br/><em>${customRoute.provenance}</em>`
          )
          .addTo(group);
      }
    }
  }, [emergencies, warehouses, vehicles, closures, deliveries, customRoute, layers]);

  return (
    <div
      ref={containerRef}
      className={`w-full ${heightClass} rounded-2xl overflow-hidden border border-cyan-500/25 shadow-xl`}
    />
  );
}
