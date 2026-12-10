import { AlertOctagon, Compass, Plus, ShieldAlert } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, Modal, ProvenanceBadge, StatusBadge } from "../components/common/UI";
import { DisasterMap } from "../components/map/DisasterMap";
import { useAuth } from "../context/AuthContext";
import type { DeliveryOrder, EmergencyRequest, RoadClosure, RoutePlan, Vehicle, Warehouse } from "../types";

export default function RouteIntelligencePage() {
  const { canOperate } = useAuth();
  const [emergencies, setEmergencies] = useState<EmergencyRequest[]>([]);
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [closures, setClosures] = useState<RoadClosure[]>([]);
  const [deliveries, setDeliveries] = useState<DeliveryOrder[]>([]);
  const [layers, setLayers] = useState({
    emergencies: true,
    warehouses: true,
    vehicles: true,
    closures: true,
    routes: true,
  });

  const [whId, setWhId] = useState<number>(0);
  const [emId, setEmId] = useState<number>(0);
  const [routePlan, setRoutePlan] = useState<RoutePlan | null>(null);
  const [closureModal, setClosureModal] = useState(false);
  const [closureForm, setClosureForm] = useState({
    name: "",
    latitude: "13.02",
    longitude: "80.23",
    radius_km: "2.0",
    severity: "blocked",
    reason: "",
  });
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [ems, whs, vehs, cls, dlvs] = await Promise.all([
        api.emergencies.list(),
        api.warehouses.list(),
        api.vehicles.list(),
        api.routes.closures(),
        api.deliveries.list(),
      ]);
      setEmergencies(ems);
      setWarehouses(whs);
      setVehicles(vehs);
      setClosures(cls);
      setDeliveries(dlvs);
      if (whs.length && whId === 0) setWhId(whs[0].id);
      if (ems.length && emId === 0) setEmId(ems[0].id);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const computeRoute = async () => {
    const wh = warehouses.find((w) => w.id === whId);
    const em = emergencies.find((e) => e.id === emId);
    if (!wh || !em) return;
    const plan = await api.routes.recommend(wh.latitude, wh.longitude, em.latitude, em.longitude);
    setRoutePlan(plan);
  };

  const handleAddClosure = async (e: FormEvent) => {
    e.preventDefault();
    await api.routes.createClosure({
      name: closureForm.name,
      latitude: Number(closureForm.latitude),
      longitude: Number(closureForm.longitude),
      radius_km: Number(closureForm.radius_km),
      severity: closureForm.severity,
      reason: closureForm.reason,
    });
    setClosureModal(false);
    await load();
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Route Intelligence & Geospatial Map</h1>
          <p className="text-xs text-slate-400">OpenStreetMap + Leaflet corridor analysis with road closure avoidance and explicit data provenance</p>
        </div>
        {canOperate && (
          <button
            onClick={() => setClosureModal(true)}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-orange-500/20 border border-orange-500/40 text-orange-200 text-xs font-semibold"
          >
            <Plus className="w-4 h-4" /> Report Road Closure
          </button>
        )}
      </div>

      {/* Safety Notice */}
      <div className="p-3.5 rounded-xl bg-amber-500/10 border border-amber-500/35 flex items-start gap-2.5 text-xs text-amber-200">
        <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
        <span>
          <strong>Decision-Support Advisory:</strong> AI route suggestions never guarantee physical road safety. Verified DB markers, external OSRM/OSM feeds, and simulated scenario hazards are explicitly labeled.
        </span>
      </div>

      {/* Controls */}
      <GlassCard className="p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="text-slate-400 font-semibold mr-1">Layers:</span>
          {(["emergencies", "warehouses", "vehicles", "closures", "routes"] as const).map((k) => (
            <button
              key={k}
              onClick={() => setLayers({ ...layers, [k]: !layers[k] })}
              className={`px-2.5 py-1 rounded-lg border capitalize transition ${
                layers[k]
                  ? "bg-cyan-500/20 border-cyan-500/45 text-cyan-200"
                  : "bg-slate-900 border-slate-800 text-slate-400"
              }`}
            >
              {k}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <select value={whId} onChange={(e) => setWhId(Number(e.target.value))} className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white">
            {warehouses.map((w) => (
              <option key={w.id} value={w.id}>{w.code}</option>
            ))}
          </select>
          <span className="text-slate-400">→</span>
          <select value={emId} onChange={(e) => setEmId(Number(e.target.value))} className="bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-white">
            {emergencies.map((em) => (
              <option key={em.id} value={em.id}>{em.request_code}</option>
            ))}
          </select>
          <button
            onClick={computeRoute}
            className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold"
          >
            <Compass className="w-3.5 h-3.5" /> Compute Route
          </button>
        </div>
      </GlassCard>

      <DisasterMap
        emergencies={emergencies}
        warehouses={warehouses}
        vehicles={vehicles}
        closures={closures}
        deliveries={deliveries}
        customRoute={routePlan}
        layers={layers}
        heightClass="h-[460px]"
      />

      {routePlan && (
        <GlassCard className="border-cyan-500/40 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-white">Recommended Route Analysis</h3>
            <ProvenanceBadge label={routePlan.provenance} />
          </div>
          <p className="text-xs text-slate-300">
            Distance: <strong className="text-cyan-300">{routePlan.distance_km} km</strong> · Estimated Transit:{" "}
            <strong className="text-white">{routePlan.estimated_minutes} min</strong> · Detour Used:{" "}
            <strong>{routePlan.alternative_route_used ? "Yes (Closures Avoided)" : "Direct Corridor"}</strong>
          </p>
          <p className="text-[11px] text-amber-300">{routePlan.safety_disclaimer}</p>
        </GlassCard>
      )}

      <GlassCard className="space-y-3">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <AlertOctagon className="w-4 h-4 text-orange-400" /> Active & Historical Road Closures
        </h2>
        <div className="grid md:grid-cols-2 gap-3">
          {closures.map((c) => (
            <div key={c.id} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-white">{c.name}</span>
                  <StatusBadge value={c.severity} />
                  <ProvenanceBadge simulated={c.is_simulated} />
                </div>
                <p className="text-[11px] text-slate-400 mt-1">{c.reason} (Radius: {c.radius_km} km)</p>
              </div>
              {canOperate && (
                <button
                  onClick={async () => {
                    await api.routes.toggleClosure(c.id);
                    await load();
                  }}
                  className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 shrink-0"
                >
                  {c.is_active ? "Deactivate" : "Activate"}
                </button>
              )}
            </div>
          ))}
        </div>
      </GlassCard>

      <Modal open={closureModal} title="Report Road Closure" onClose={() => setClosureModal(false)}>
        <form onSubmit={handleAddClosure} className="space-y-3 text-xs">
          <input required placeholder="Zone Name" value={closureForm.name} onChange={(e) => setClosureForm({ ...closureForm, name: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <div className="grid grid-cols-3 gap-3">
            <input type="number" step="any" required value={closureForm.latitude} onChange={(e) => setClosureForm({ ...closureForm, latitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input type="number" step="any" required value={closureForm.longitude} onChange={(e) => setClosureForm({ ...closureForm, longitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input type="number" step="any" required value={closureForm.radius_km} onChange={(e) => setClosureForm({ ...closureForm, radius_km: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <select value={closureForm.severity} onChange={(e) => setClosureForm({ ...closureForm, severity: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white">
            <option value="blocked">Blocked</option>
            <option value="flooded">Flooded</option>
            <option value="restricted">Restricted</option>
          </select>
          <input required placeholder="Reason / Advisory" value={closureForm.reason} onChange={(e) => setClosureForm({ ...closureForm, reason: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <button type="submit" className="w-full py-2.5 rounded-xl bg-orange-600 text-white font-semibold">
            Save Closure
          </button>
        </form>
      </Modal>
    </div>
  );
}
