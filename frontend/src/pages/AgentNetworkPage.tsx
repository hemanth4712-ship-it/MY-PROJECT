import { CloudRain, Cpu, RefreshCw, RotateCcw } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api/client";
import { AnimatedAgentGraph } from "../components/agents/AnimatedAgentGraph";
import { GlassCard, LoadingState, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { AgentExecution, EmergencyRequest } from "../types";

export default function AgentNetworkPage() {
  const { canOperate } = useAuth();
  const [executions, setExecutions] = useState<AgentExecution[]>([]);
  const [emergencies, setEmergencies] = useState<EmergencyRequest[]>([]);
  const [selectedExec, setSelectedExec] = useState<AgentExecution | null>(null);
  const [selectedEmergencyId, setSelectedEmergencyId] = useState<number>(0);
  const [weatherOut, setWeatherOut] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const [execs, ems] = await Promise.all([api.agents.executions(), api.emergencies.list()]);
      setExecutions(execs);
      setEmergencies(ems);
      if (execs.length > 0 && !selectedExec) setSelectedExec(execs[0]);
      if (ems.length > 0 && selectedEmergencyId === 0) setSelectedEmergencyId(ems[0].id);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const triggerOrchestrate = async () => {
    if (!selectedEmergencyId) return;
    setRunning(true);
    try {
      const res = await api.agents.orchestrate(selectedEmergencyId);
      setSelectedExec(res);
      const list = await api.agents.executions();
      setExecutions(list);
    } finally {
      setRunning(false);
    }
  };

  const retryExec = async (id: number) => {
    setRunning(true);
    try {
      const res = await api.agents.retry(id);
      setSelectedExec(res);
      const list = await api.agents.executions();
      setExecutions(list);
    } finally {
      setRunning(false);
    }
  };

  const checkWeather = async () => {
    const res = await api.agents.weatherCheck();
    setWeatherOut(res);
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">AI Agent Network</h1>
          <p className="text-xs text-slate-400">Real-time 7-agent orchestration trace, structured JSON payloads, retries, and weather intelligence</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={checkWeather}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl glass-panel hover:border-cyan-500/40 text-xs font-semibold text-cyan-200"
          >
            <CloudRain className="w-4 h-4" /> Run Weather Agent
          </button>

          {canOperate && emergencies.length > 0 && (
            <div className="flex items-center gap-2">
              <select
                value={selectedEmergencyId}
                onChange={(e) => setSelectedEmergencyId(Number(e.target.value))}
                className="bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-white"
              >
                {emergencies.map((em) => (
                  <option key={em.id} value={em.id}>
                    {em.request_code} — {em.title.slice(0, 32)}
                  </option>
                ))}
              </select>
              <button
                onClick={triggerOrchestrate}
                disabled={running}
                className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold disabled:opacity-50"
              >
                <Cpu className="w-4 h-4" /> {running ? "Orchestrating..." : "Trigger Swarm"}
              </button>
            </div>
          )}
        </div>
      </div>

      {weatherOut && (
        <GlassCard className="border-cyan-500/35">
          <div className="text-xs font-bold text-cyan-300 mb-1">Weather Intelligence Agent Output</div>
          <pre className="text-[11px] font-mono text-slate-200 overflow-x-auto">{JSON.stringify(weatherOut, null, 2)}</pre>
        </GlassCard>
      )}

      <AnimatedAgentGraph execution={selectedExec} />

      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">Execution History</h2>
            <button onClick={load} className="text-slate-400 hover:text-white">
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
          {executions.length === 0 ? (
            <p className="text-xs text-slate-400">No executions recorded yet.</p>
          ) : (
            <div className="space-y-2 max-h-[420px] overflow-y-auto pr-1">
              {executions.map((ex) => (
                <button
                  key={ex.id}
                  onClick={() => setSelectedExec(ex)}
                  className={`w-full text-left p-3 rounded-xl border transition ${
                    selectedExec?.id === ex.id
                      ? "bg-blue-600/20 border-cyan-500/45"
                      : "bg-slate-900/75 border-slate-800 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono text-cyan-300">{ex.execution_uuid}</span>
                    <StatusBadge value={ex.status} />
                  </div>
                  <p className="text-[11px] text-slate-300 mt-1 line-clamp-2">{ex.summary}</p>
                </button>
              ))}
            </div>
          )}
        </GlassCard>

        <GlassCard className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">Structured Agent Messages</h2>
            {canOperate && selectedExec && (
              <button
                onClick={() => retryExec(selectedExec.id)}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Re-run Pipeline
              </button>
            )}
          </div>

          {!selectedExec ? (
            <p className="text-xs text-slate-400">Select an execution on the left to inspect its structured JSON log.</p>
          ) : (
            <div className="space-y-3 max-h-[420px] overflow-y-auto pr-1">
              {selectedExec.messages.map((m) => (
                <div key={m.id} className="p-3 rounded-xl bg-slate-900/85 border border-slate-800 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold text-white">
                      Step {m.step_index}: {m.sender_agent} → {m.recipient_agent}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="text-[10px] font-mono text-slate-400">{m.duration_ms}ms</span>
                      <StatusBadge value={m.status} />
                    </div>
                  </div>
                  <p className="text-xs text-cyan-200">{m.rationale}</p>
                  <pre className="text-[10px] font-mono bg-black/50 p-2.5 rounded-lg text-slate-300 overflow-x-auto">
                    {JSON.stringify(m.payload_json, null, 2)}
                  </pre>
                </div>
              ))}
            </div>
          )}
        </GlassCard>
      </div>
    </div>
  );
}
