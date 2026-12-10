import { Cpu, Eye, Plus, Search, Trash2 } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { EmptyState, GlassCard, LoadingState, Modal, ProvenanceBadge, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { EmergencyRequest } from "../types";

export default function EmergenciesPage() {
  const { canOperate } = useAuth();
  const navigate = useNavigate();
  const [items, setItems] = useState<EmergencyRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [feedback, setFeedback] = useState("");

  const [form, setForm] = useState({
    title: "",
    disaster_category: "flood",
    location_name: "",
    latitude: "13.04",
    longitude: "80.23",
    affected_people: "250",
    food_required: "200",
    water_required: "300",
    medicine_required: "80",
    description: "",
    priority: "high",
  });

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.emergencies.list({
        search: search || undefined,
        priority: priorityFilter || undefined,
      });
      setItems(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [priorityFilter]);

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    await api.emergencies.create({
      title: form.title,
      disaster_category: form.disaster_category,
      location_name: form.location_name,
      latitude: Number(form.latitude),
      longitude: Number(form.longitude),
      affected_people: Number(form.affected_people),
      food_required: Number(form.food_required),
      water_required: Number(form.water_required),
      medicine_required: Number(form.medicine_required),
      description: form.description,
      priority: form.priority as EmergencyRequest["priority"],
    });
    setModalOpen(false);
    setForm({ ...form, title: "", location_name: "", description: "" });
    await load();
  };

  const handleAnalyze = async (id: number) => {
    setBusyId(id);
    setFeedback("");
    try {
      const ex = await api.emergencies.analyze(id);
      setFeedback(`7-Agent Swarm completed ${ex.execution_uuid}: ${ex.summary}`);
      await load();
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : "Orchestration failed");
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (id: number) => {
    await api.emergencies.remove(id);
    await load();
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Emergency Operations</h1>
          <p className="text-xs text-slate-400">Create, search, triage, and dispatch 7-agent swarm pipelines on emergency requests</p>
        </div>
        {canOperate && (
          <button
            onClick={() => setModalOpen(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold hover:brightness-110 transition"
          >
            <Plus className="w-4 h-4" /> New Emergency Request
          </button>
        )}
      </div>

      {feedback && (
        <div className="p-3 rounded-xl bg-cyan-500/15 border border-cyan-500/35 text-cyan-200 text-xs">
          {feedback}
        </div>
      )}

      <GlassCard className="p-4 flex flex-wrap gap-3 items-center">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            load();
          }}
          className="flex-1 min-w-[220px] flex items-center gap-2"
        >
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search code, title, or location..."
              className="w-full bg-slate-900/90 border border-slate-700 rounded-xl pl-9 pr-3 py-2 text-xs text-white outline-none focus:border-cyan-500"
            />
          </div>
          <button type="submit" className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white">
            Search
          </button>
        </form>

        <select
          value={priorityFilter}
          onChange={(e) => setPriorityFilter(e.target.value)}
          className="bg-slate-900/90 border border-slate-700 rounded-xl px-3 py-2 text-xs text-white outline-none"
        >
          <option value="">All Priorities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </GlassCard>

      {loading ? (
        <LoadingState />
      ) : items.length === 0 ? (
        <EmptyState title="No emergency requests match your filter" description="Adjust search criteria or submit a new emergency request." />
      ) : (
        <div className="grid gap-3">
          {items.map((em) => (
            <GlassCard key={em.id} className="glass-panel-hover p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-mono text-cyan-300">{em.request_code}</span>
                  <StatusBadge value={em.priority} />
                  <StatusBadge value={em.status} />
                  <ProvenanceBadge simulated={em.is_simulated} />
                </div>
                <h3 className="text-base font-bold text-white">{em.title}</h3>
                <p className="text-xs text-slate-400">
                  {em.location_name} ({em.latitude.toFixed(4)}, {em.longitude.toFixed(4)}) · Category:{" "}
                  <span className="text-slate-200 uppercase">{em.disaster_category}</span> · Affected:{" "}
                  <span className="text-orange-300 font-semibold">{em.affected_people}</span>
                </p>
                <p className="text-xs text-slate-300">
                  Demand — Food: {em.food_required} · Water: {em.water_required} · Medicine: {em.medicine_required}
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2 shrink-0">
                <button
                  onClick={() => navigate(`/app/emergencies/${em.id}`)}
                  className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white transition"
                >
                  <Eye className="w-3.5 h-3.5" /> Profile
                </button>
                {canOperate && (
                  <>
                    <button
                      onClick={() => handleAnalyze(em.id)}
                      disabled={busyId === em.id}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-blue-600/25 hover:bg-blue-600/40 border border-cyan-500/40 text-xs font-semibold text-cyan-200 transition disabled:opacity-50"
                    >
                      <Cpu className="w-3.5 h-3.5" />
                      {busyId === em.id ? "Running Swarm..." : "Run AI Agents"}
                    </button>
                    <button
                      onClick={() => handleDelete(em.id)}
                      className="p-2 rounded-xl bg-red-500/10 hover:bg-red-500/25 border border-red-500/30 text-red-300 transition"
                      aria-label="Delete emergency"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </>
                )}
              </div>
            </GlassCard>
          ))}
        </div>
      )}

      <Modal open={modalOpen} title="Submit Emergency Request" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleCreate} className="space-y-3 text-xs">
          <div className="grid sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 mb-1">Emergency Title</label>
              <input
                required
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Category</label>
              <select
                value={form.disaster_category}
                onChange={(e) => setForm({ ...form, disaster_category: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              >
                <option value="flood">Flood</option>
                <option value="earthquake">Earthquake</option>
                <option value="cyclone">Cyclone</option>
                <option value="heavy_rainfall">Heavy Rainfall</option>
                <option value="landslide">Landslide</option>
                <option value="other">Other</option>
              </select>
            </div>
          </div>

          <div className="grid sm:grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-300 mb-1">Location</label>
              <input
                required
                value={form.location_name}
                onChange={(e) => setForm({ ...form, location_name: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Latitude</label>
              <input
                type="number"
                step="any"
                required
                value={form.latitude}
                onChange={(e) => setForm({ ...form, latitude: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Longitude</label>
              <input
                type="number"
                step="any"
                required
                value={form.longitude}
                onChange={(e) => setForm({ ...form, longitude: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div>
              <label className="block text-slate-300 mb-1">Affected People</label>
              <input
                type="number"
                required
                value={form.affected_people}
                onChange={(e) => setForm({ ...form, affected_people: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Food Units</label>
              <input
                type="number"
                required
                value={form.food_required}
                onChange={(e) => setForm({ ...form, food_required: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Water Cases</label>
              <input
                type="number"
                required
                value={form.water_required}
                onChange={(e) => setForm({ ...form, water_required: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
            <div>
              <label className="block text-slate-300 mb-1">Medicines</label>
              <input
                type="number"
                required
                value={form.medicine_required}
                onChange={(e) => setForm({ ...form, medicine_required: e.target.value })}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
              />
            </div>
          </div>

          <div>
            <label className="block text-slate-300 mb-1">Description</label>
            <textarea
              rows={2}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>

          <button
            type="submit"
            className="w-full py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold"
          >
            Create Emergency Request
          </button>
        </form>
      </Modal>
    </div>
  );
}
