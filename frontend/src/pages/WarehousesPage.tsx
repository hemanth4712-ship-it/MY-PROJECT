import { Mail, Phone, Plus } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, Modal, StatusBadge } from "../components/common/UI";
import { DisasterMap } from "../components/map/DisasterMap";
import { useAuth } from "../context/AuthContext";
import type { Warehouse } from "../types";

export default function WarehousesPage() {
  const { canOperate } = useAuth();
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    code: "",
    name: "",
    location_name: "",
    latitude: "13.05",
    longitude: "80.22",
    storage_capacity: "15000",
    contact_name: "",
    contact_phone: "",
    contact_email: "",
  });

  const load = async () => {
    setLoading(true);
    try {
      setWarehouses(await api.warehouses.list());
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    await api.warehouses.create({
      ...form,
      latitude: Number(form.latitude),
      longitude: Number(form.longitude),
      storage_capacity: Number(form.storage_capacity),
    });
    setModalOpen(false);
    await load();
  };

  const toggleStatus = async (wh: Warehouse) => {
    const next = wh.operational_status === "operational" ? "limited" : "operational";
    await api.warehouses.update(wh.id, { operational_status: next });
    await load();
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Warehouse Network</h1>
          <p className="text-xs text-slate-400">Regional staging depots, storage capacities, and geospatial coordinates</p>
        </div>
        {canOperate && (
          <button
            onClick={() => setModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold"
          >
            <Plus className="w-4 h-4" /> Register Warehouse
          </button>
        )}
      </div>

      <DisasterMap warehouses={warehouses} layers={{ warehouses: true }} heightClass="h-[340px]" />

      <div className="grid md:grid-cols-2 gap-4">
        {warehouses.map((wh) => (
          <GlassCard key={wh.id} className="space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="text-xs font-mono text-cyan-300">{wh.code}</div>
                <h3 className="text-base font-bold text-white">{wh.name}</h3>
                <p className="text-xs text-slate-400">{wh.location_name}</p>
              </div>
              <StatusBadge value={wh.operational_status} />
            </div>

            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="p-2.5 rounded-xl bg-slate-900/80">
                <div className="text-[10px] text-slate-400">Capacity</div>
                <div className="font-bold text-white">{wh.storage_capacity.toLocaleString()}</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900/80">
                <div className="text-[10px] text-slate-400">Total Stock</div>
                <div className="font-bold text-cyan-300">{wh.total_stock.toLocaleString()}</div>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-900/80">
                <div className="text-[10px] text-slate-400">Available</div>
                <div className="font-bold text-emerald-300">{wh.total_available.toLocaleString()}</div>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs text-slate-400">
              <div className="flex items-center gap-3">
                <span className="flex items-center gap-1"><Phone className="w-3.5 h-3.5 text-cyan-400" /> {wh.contact_phone}</span>
                <span className="flex items-center gap-1"><Mail className="w-3.5 h-3.5 text-cyan-400" /> {wh.contact_email}</span>
              </div>
              {canOperate && (
                <button
                  onClick={() => toggleStatus(wh)}
                  className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200"
                >
                  Toggle Status
                </button>
              )}
            </div>
          </GlassCard>
        ))}
      </div>

      <Modal open={modalOpen} title="Register New Warehouse" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleCreate} className="space-y-3 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <input required placeholder="Code (e.g. WH-EAST-05)" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input required placeholder="Warehouse Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <input required placeholder="Location Address" value={form.location_name} onChange={(e) => setForm({ ...form, location_name: e.target.value })} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <div className="grid grid-cols-3 gap-3">
            <input type="number" step="any" required placeholder="Latitude" value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input type="number" step="any" required placeholder="Longitude" value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input type="number" required placeholder="Capacity" value={form.storage_capacity} onChange={(e) => setForm({ ...form, storage_capacity: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <input required placeholder="Contact Name" value={form.contact_name} onChange={(e) => setForm({ ...form, contact_name: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input required placeholder="Phone" value={form.contact_phone} onChange={(e) => setForm({ ...form, contact_phone: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
            <input required placeholder="Email" value={form.contact_email} onChange={(e) => setForm({ ...form, contact_email: e.target.value })} className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
          <button type="submit" className="w-full py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold">
            Save Warehouse
          </button>
        </form>
      </Modal>
    </div>
  );
}
