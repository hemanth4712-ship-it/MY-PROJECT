import { CheckCircle2, History, Play, Plus, XCircle } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, Modal, ProvenanceBadge, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { DeliveryOrder, Vehicle, VehicleHistory, Warehouse } from "../types";

export default function FleetPage() {
  const { canOperate } = useAuth();
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [deliveries, setDeliveries] = useState<DeliveryOrder[]>([]);
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [history, setHistory] = useState<VehicleHistory[] | null>(null);
  const [historyTitle, setHistoryTitle] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    vehicle_code: "",
    name: "",
    vehicle_type: "cargo_truck",
    capacity_units: "1500",
    current_location: "Chennai Central Staging",
    latitude: "13.06",
    longitude: "80.24",
    assigned_warehouse_id: "",
  });

  const load = async () => {
    setLoading(true);
    try {
      const [v, d, w] = await Promise.all([api.vehicles.list(), api.deliveries.list(), api.warehouses.list()]);
      setVehicles(v);
      setDeliveries(d);
      setWarehouses(w);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    await api.vehicles.create({
      vehicle_code: form.vehicle_code,
      name: form.name,
      vehicle_type: form.vehicle_type,
      capacity_units: Number(form.capacity_units),
      current_location: form.current_location,
      latitude: Number(form.latitude),
      longitude: Number(form.longitude),
      assigned_warehouse_id: form.assigned_warehouse_id ? Number(form.assigned_warehouse_id) : null,
    });
    setModalOpen(false);
    await load();
  };

  const openHistory = async (v: Vehicle) => {
    const h = await api.vehicles.history(v.id);
    setHistoryTitle(`${v.vehicle_code} — ${v.name}`);
    setHistory(h);
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Fleet & Delivery Operations</h1>
          <p className="text-xs text-slate-400">Vehicle capacity validation, human-approved dispatches, and movement telemetry</p>
        </div>
        {canOperate && (
          <button
            onClick={() => setModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold"
          >
            <Plus className="w-4 h-4" /> Add Vehicle
          </button>
        )}
      </div>

      {/* Vehicles Grid */}
      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-4">
        {vehicles.map((v) => (
          <GlassCard key={v.id} className="space-y-2.5">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="text-xs font-mono text-cyan-300">{v.vehicle_code}</div>
                <h3 className="text-sm font-bold text-white">{v.name}</h3>
              </div>
              <StatusBadge value={v.availability_status} />
            </div>
            <div className="text-xs text-slate-400 space-y-1">
              <div>Type: <span className="text-slate-200 uppercase">{v.vehicle_type.replace("_", " ")}</span></div>
              <div>Capacity: <span className="text-cyan-300 font-semibold">{v.capacity_units} units</span></div>
              <div>Location: <span className="text-slate-300">{v.current_location}</span></div>
              <div>Delivery State: <span className="text-slate-200">{v.delivery_status}</span></div>
            </div>
            <button
              onClick={() => openHistory(v)}
              className="w-full flex items-center justify-center gap-1.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200"
            >
              <History className="w-3.5 h-3.5" /> Movement History
            </button>
          </GlassCard>
        ))}
      </div>

      {/* Delivery Orders Queue */}
      <GlassCard className="space-y-3">
        <h2 className="text-sm font-bold text-white">Delivery Orders & Approval Queue</h2>
        {deliveries.length === 0 ? (
          <p className="text-xs text-slate-400 py-4">No delivery orders generated yet.</p>
        ) : (
          <div className="space-y-3">
            {deliveries.map((d) => (
              <div key={d.id} className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs text-cyan-300 font-bold">{d.order_code}</span>
                    <StatusBadge value={d.status} />
                    <ProvenanceBadge simulated={d.is_simulated} />
                  </div>
                  <div className="text-xs text-slate-300">
                    Emergency #{d.emergency_request_id} · Warehouse #{d.warehouse_id} · Vehicle #{d.vehicle_id || "None"} ·{" "}
                    {d.distance_km} km · Progress: {d.progress_percent}%
                  </div>
                </div>

                {canOperate && (
                  <div className="flex flex-wrap gap-2">
                    {d.status === "pending_approval" && (
                      <>
                        <button
                          onClick={async () => {
                            await api.deliveries.approve(d.id, "Approved from Fleet Console");
                            await load();
                          }}
                          className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold"
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" /> Approve
                        </button>
                        <button
                          onClick={async () => {
                            await api.deliveries.reject(d.id, "Rejected from Fleet Console");
                            await load();
                          }}
                          className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-red-600/20 border border-red-500/40 text-red-200 text-xs font-semibold"
                        >
                          <XCircle className="w-3.5 h-3.5" /> Reject
                        </button>
                      </>
                    )}
                    {(d.status === "approved" || d.status === "in_transit") && (
                      <button
                        onClick={async () => {
                          await api.deliveries.advance(d.id);
                          await load();
                        }}
                        className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold"
                      >
                        <Play className="w-3.5 h-3.5" /> Advance Transit
                      </button>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </GlassCard>

      <Modal open={modalOpen} title="Add Fleet Vehicle" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleCreate} className="space-y-3 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <input required placeholder="Code (e.g. VEH-TRK-09)" value={form.vehicle_code} onChange={(e) => setForm({ ...form, vehicle_code: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input required placeholder="Vehicle Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <select value={form.vehicle_type} onChange={(e) => setForm({ ...form, vehicle_type: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white">
              <option value="cargo_truck">Cargo Truck</option>
              <option value="water_tanker">Water Tanker</option>
              <option value="medical_unit">Medical Unit</option>
              <option value="rescue_van">Rescue Van</option>
              <option value="boat">Flood Boat</option>
              <option value="helicopter">Helicopter</option>
            </select>
            <input type="number" required placeholder="Capacity Units" value={form.capacity_units} onChange={(e) => setForm({ ...form, capacity_units: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <select value={form.assigned_warehouse_id} onChange={(e) => setForm({ ...form, assigned_warehouse_id: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white">
            <option value="">Unassigned Warehouse</option>
            {warehouses.map((w) => (
              <option key={w.id} value={w.id}>{w.code} — {w.name}</option>
            ))}
          </select>
          <input required placeholder="Current Location" value={form.current_location} onChange={(e) => setForm({ ...form, current_location: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <div className="grid grid-cols-2 gap-3">
            <input type="number" step="any" required value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input type="number" step="any" required value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <button type="submit" className="w-full py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold">
            Register Vehicle
          </button>
        </form>
      </Modal>

      <Modal open={Boolean(history)} title={`Movement History: ${historyTitle}`} onClose={() => setHistory(null)}>
        <div className="space-y-2 text-xs">
          {(history || []).map((h) => (
            <div key={h.id} className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
              <div className="flex justify-between">
                <StatusBadge value={h.status} />
                <span className="text-[10px] text-slate-400">{new Date(h.recorded_at).toLocaleString()}</span>
              </div>
              <div className="mt-1 text-slate-200">{h.location_name} ({h.latitude.toFixed(4)}, {h.longitude.toFixed(4)})</div>
              <div className="text-slate-400">{h.notes}</div>
            </div>
          ))}
        </div>
      </Modal>
    </div>
  );
}
