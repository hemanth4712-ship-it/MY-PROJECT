import { CheckCircle2, FastForward, Pause, Play, RotateCcw, ShieldAlert, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, ProvenanceBadge, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { DeliveryOrder, SimulationScenario, SimulationSession } from "../types";

export default function SimulationPage() {
  const { canOperate } = useAuth();
  const [scenarios, setScenarios] = useState<SimulationScenario[]>([]);
  const [session, setSession] = useState<SimulationSession | null>(null);
  const [simDeliveries, setSimDeliveries] = useState<DeliveryOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const [scs, cur, dlvs] = await Promise.all([
        api.simulation.scenarios(),
        api.simulation.current(),
        api.deliveries.list(),
      ]);
      setScenarios(scs);
      setSession(cur);
      const orderIds = new Set(cur?.state_json?.delivery_order_ids || []);
      setSimDeliveries(dlvs.filter((d) => orderIds.has(d.id)));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const runAction = async (fn: () => Promise<unknown>) => {
    setBusy(true);
    setError("");
    try {
      await fn();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Simulation action failed");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Live Disaster Simulation Engine</h1>
        <p className="text-xs text-slate-400">
          Execute end-to-end disaster scenarios through the real 7-agent pipeline, inventory locks, and mandatory human approval gate
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-500/15 border border-red-500/35 text-red-200 text-xs flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Scenario Selector Cards */}
      <div className="grid md:grid-cols-3 gap-4">
        {scenarios.map((sc) => (
          <GlassCard key={sc.key} className="glass-panel-hover space-y-3 border border-orange-500/25">
            <div className="flex items-center justify-between">
              <StatusBadge value={sc.severity} />
              <ProvenanceBadge simulated label="Scenario Engine" />
            </div>
            <h3 className="text-base font-bold text-white">{sc.name}</h3>
            <p className="text-xs text-slate-400">
              {sc.weather.condition} · Rain {sc.weather.rainfall_mm_hr} mm/hr · Wind {sc.weather.wind_kph} km/h
            </p>
            <div className="text-[11px] text-slate-300">
              Generates {sc.emergencies_count} emergencies & {sc.closures_count} road closure(s)
            </div>
            {canOperate && (
              <button
                onClick={() => runAction(() => api.simulation.start(sc.key))}
                disabled={busy}
                className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl bg-gradient-to-r from-orange-600 to-amber-500 text-white text-xs font-semibold hover:brightness-110 disabled:opacity-50"
              >
                <Play className="w-3.5 h-3.5" /> Start Simulation
              </button>
            )}
          </GlassCard>
        ))}
      </div>

      {/* Active Simulation Session */}
      {session && (
        <div className="space-y-4">
          <GlassCard className="space-y-4 border-cyan-500/35">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs text-cyan-300">{session.session_code}</span>
                  <StatusBadge value={session.status} />
                  <span className="text-xs text-slate-400">Pipeline Step {session.current_step} / 14</span>
                </div>
                <h2 className="text-lg font-bold text-white mt-1">{session.scenario_name}</h2>
              </div>

              {canOperate && (
                <div className="flex flex-wrap gap-2">
                  {session.status !== "paused" ? (
                    <button
                      onClick={() => runAction(() => api.simulation.pause(session.id))}
                      disabled={busy || session.status === "completed"}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-amber-600/25 border border-amber-500/40 text-amber-200 text-xs font-semibold disabled:opacity-40"
                    >
                      <Pause className="w-3.5 h-3.5" /> Pause
                    </button>
                  ) : (
                    <button
                      onClick={() => runAction(() => api.simulation.resume(session.id))}
                      disabled={busy}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-emerald-600 text-white text-xs font-semibold"
                    >
                      <Play className="w-3.5 h-3.5" /> Resume
                    </button>
                  )}

                  <button
                    onClick={() => runAction(() => api.simulation.step(session.id))}
                    disabled={busy || session.status === "completed" || session.status === "paused"}
                    className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold disabled:opacity-40"
                  >
                    <FastForward className="w-3.5 h-3.5" /> Execute Delivery Step
                  </button>

                  <button
                    onClick={() => runAction(() => api.simulation.reset(session.id))}
                    disabled={busy}
                    className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-red-600/20 border border-red-500/40 text-red-200 text-xs font-semibold"
                  >
                    <RotateCcw className="w-3.5 h-3.5" /> Reset Simulation
                  </button>
                </div>
              )}
            </div>

            {/* Simulated Delivery Proposals Awaiting Approval */}
            <div className="space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                Simulated Delivery Proposals (Human Approval Gate)
              </h3>
              {simDeliveries.map((d) => (
                <div key={d.id} className="p-3 rounded-xl bg-slate-900/85 border border-slate-800 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs text-cyan-300 font-bold">{d.order_code}</span>
                      <StatusBadge value={d.status} />
                    </div>
                    <div className="text-xs text-slate-400 mt-0.5">
                      Distance: {d.distance_km} km · ETA: {d.estimated_minutes} min · Progress: {d.progress_percent}%
                    </div>
                  </div>
                  {canOperate && d.status === "pending_approval" && (
                    <div className="flex gap-2">
                      <button
                        onClick={() => runAction(() => api.deliveries.approve(d.id, "Human approved inside simulation"))}
                        className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold"
                      >
                        <CheckCircle2 className="w-3.5 h-3.5" /> Approve Dispatch
                      </button>
                      <button
                        onClick={() => runAction(() => api.deliveries.reject(d.id, "Human rejected inside simulation"))}
                        className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-red-600/20 border border-red-500/40 text-red-200 text-xs font-semibold"
                      >
                        <XCircle className="w-3.5 h-3.5" /> Reject
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </GlassCard>

          {/* Report & Agent Logs */}
          <div className="grid lg:grid-cols-2 gap-4">
            <GlassCard className="space-y-2">
              <h3 className="text-sm font-bold text-white">Simulation Agent & Execution Logs</h3>
              <div className="max-h-64 overflow-y-auto space-y-1.5 font-mono text-[11px] text-slate-300 bg-black/40 p-3 rounded-xl">
                {(session.state_json?.logs || []).map((line, i) => (
                  <div key={i}>{line}</div>
                ))}
              </div>
            </GlassCard>

            <GlassCard className="space-y-2">
              <h3 className="text-sm font-bold text-white">Operation Summary Report</h3>
              {Object.keys(session.report_json || {}).length === 0 ? (
                <p className="text-xs text-slate-400 py-6">
                  Approve the simulated delivery proposals and step through execution to generate the final simulation report.
                </p>
              ) : (
                <pre className="text-xs font-mono text-emerald-200 bg-black/40 p-3 rounded-xl overflow-x-auto">
                  {JSON.stringify(session.report_json, null, 2)}
                </pre>
              )}
            </GlassCard>
          </div>
        </div>
      )}
    </div>
  );
}
