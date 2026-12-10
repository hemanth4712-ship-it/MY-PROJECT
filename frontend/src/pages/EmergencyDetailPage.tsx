import { ArrowLeft, CheckCircle2, Cpu, Play, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { GlassCard, LoadingState, ProvenanceBadge, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { DeliveryOrder, EmergencyRequest } from "../types";

export default function EmergencyDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { canOperate } = useAuth();
  const [emergency, setEmergency] = useState<EmergencyRequest | null>(null);
  const [deliveries, setDeliveries] = useState<DeliveryOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const load = async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [em, dlv] = await Promise.all([
        api.emergencies.get(Number(id)),
        api.emergencies.deliveries(Number(id)),
      ]);
      setEmergency(em);
      setDeliveries(dlv);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [id]);

  const runAgents = async () => {
    if (!emergency) return;
    setBusy(true);
    try {
      await api.emergencies.analyze(emergency.id);
      await load();
    } finally {
      setBusy(false);
    }
  };

  const approveOrder = async (orderId: number) => {
    await api.deliveries.approve(orderId, "Approved via Emergency Profile");
    await load();
  };

  const rejectOrder = async (orderId: number) => {
    await api.deliveries.reject(orderId, "Rejected via Emergency Profile");
    await load();
  };

  const advanceOrder = async (orderId: number) => {
    await api.deliveries.advance(orderId);
    await load();
  };

  if (loading) return <LoadingState />;
  if (!emergency) return <div className="text-slate-300">Emergency request not found.</div>;

  return (
    <div className="space-y-6">
      <button
        onClick={() => navigate("/app/emergencies")}
        className="flex items-center gap-1.5 text-xs text-cyan-300 hover:underline"
      >
        <ArrowLeft className="w-4 h-4" /> Back to Emergency Operations
      </button>

      <GlassCard className="space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-mono text-cyan-300">{emergency.request_code}</span>
              <StatusBadge value={emergency.priority} />
              <StatusBadge value={emergency.status} />
              <ProvenanceBadge simulated={emergency.is_simulated} />
            </div>
            <h1 className="text-2xl font-bold text-white">{emergency.title}</h1>
            <p className="text-xs text-slate-400">
              {emergency.location_name} ({emergency.latitude}, {emergency.longitude}) · Category: {emergency.disaster_category}
            </p>
          </div>

          {canOperate && (
            <button
              onClick={runAgents}
              disabled={busy}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold"
            >
              <Cpu className="w-4 h-4" />
              {busy ? "Running 7-Agent Swarm..." : "Analyze & Generate Proposal"}
            </button>
          )}
        </div>

        <p className="text-sm text-slate-300">{emergency.description || "No description provided."}</p>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
          <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="text-[11px] text-slate-400">Affected Population</div>
            <div className="text-xl font-bold text-orange-300">{emergency.affected_people}</div>
          </div>
          <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="text-[11px] text-slate-400">Food Required</div>
            <div className="text-xl font-bold text-white">{emergency.food_required}</div>
          </div>
          <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="text-[11px] text-slate-400">Water Required</div>
            <div className="text-xl font-bold text-cyan-300">{emergency.water_required}</div>
          </div>
          <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="text-[11px] text-slate-400">Medicine Required</div>
            <div className="text-xl font-bold text-emerald-300">{emergency.medicine_required}</div>
          </div>
        </div>

        <div className="p-3.5 rounded-xl bg-blue-950/40 border border-blue-500/30 text-xs text-blue-100">
          <strong className="text-cyan-300">AI Swarm Rationale:</strong> {emergency.ai_rationale}
        </div>
      </GlassCard>

      <div className="space-y-3">
        <h2 className="text-lg font-bold text-white">Proposed & Active Delivery Orders</h2>
        {deliveries.length === 0 ? (
          <GlassCard className="text-xs text-slate-400">
            No delivery orders generated yet. Run the 7-Agent Swarm above to generate a human-approval relief plan.
          </GlassCard>
        ) : (
          deliveries.map((d) => (
            <GlassCard key={d.id} className="space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-sm text-cyan-300 font-bold">{d.order_code}</span>
                  <StatusBadge value={d.status} />
                  <ProvenanceBadge simulated={d.is_simulated} />
                </div>
                <div className="text-xs text-slate-300">
                  Distance: {d.distance_km} km · ETA: {d.estimated_minutes} min · Progress: {d.progress_percent}%
                </div>
              </div>

              <div className="flex flex-wrap gap-2">
                {d.items.map((it) => (
                  <span key={it.id} className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-200">
                    {it.category.replace(/_/g, " ")}: {it.quantity_allocated} units
                  </span>
                ))}
              </div>

              {canOperate && (
                <div className="flex flex-wrap gap-2 pt-1">
                  {d.status === "pending_approval" && (
                    <>
                      <button
                        onClick={() => approveOrder(d.id)}
                        className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold"
                      >
                        <CheckCircle2 className="w-4 h-4" /> Approve & Dispatch
                      </button>
                      <button
                        onClick={() => rejectOrder(d.id)}
                        className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-red-600/20 border border-red-500/40 hover:bg-red-600/35 text-red-200 text-xs font-semibold"
                      >
                        <XCircle className="w-4 h-4" /> Reject Proposal
                      </button>
                    </>
                  )}
                  {(d.status === "approved" || d.status === "in_transit") && (
                    <button
                      onClick={() => advanceOrder(d.id)}
                      className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold"
                    >
                      <Play className="w-4 h-4" /> Advance Delivery Progress
                    </button>
                  )}
                </div>
              )}
            </GlassCard>
          ))
        )}
      </div>
    </div>
  );
}
