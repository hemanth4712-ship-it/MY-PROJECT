import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, CloudRain, Compass, Cpu, Package, ShieldAlert, Truck, UserCheck } from "lucide-react";
import type { AgentExecution } from "../../types";

const SWARM_NODES = [
  { name: "Weather Intelligence", role: "Agent 1 · Risk & Rain", icon: CloudRain, color: "from-sky-500 to-cyan-400" },
  { name: "Emergency Analyst", role: "Agent 2 · Triage & Demand", icon: ShieldAlert, color: "from-orange-500 to-amber-400" },
  { name: "Resource Intelligence", role: "Agent 3 · Stock Allocation", icon: Package, color: "from-emerald-500 to-teal-400" },
  { name: "Fleet Intelligence", role: "Agent 4 · Vehicle Match", icon: Truck, color: "from-blue-600 to-indigo-400" },
  { name: "Route Intelligence", role: "Agent 5 · Corridor & Detour", icon: Compass, color: "from-cyan-500 to-blue-400" },
  { name: "Logistics Coordinator", role: "Agent 6 · Delivery Draft", icon: Cpu, color: "from-violet-500 to-purple-400" },
  { name: "Central Orchestrator", role: "Agent 7 · Conflict & Plan", icon: CheckCircle2, color: "from-cyan-400 to-emerald-400" },
  { name: "Human Approval", role: "Authorized Gate", icon: UserCheck, color: "from-amber-500 to-orange-500" },
];

export function AnimatedAgentGraph({ execution }: { execution: AgentExecution | null }) {
  const msgBySender = new Map((execution?.messages || []).map((m) => [m.sender_agent, m]));

  return (
    <div className="glass-panel rounded-2xl p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-bold text-white uppercase tracking-wider">
            Multi-Agent Communication Topology
          </h3>
          <p className="text-xs text-slate-400">
            {execution
              ? `Active Trace: ${execution.execution_uuid} · Status: ${execution.status.toUpperCase()}`
              : "Select or trigger an orchestration run to inspect live agent hops"}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {SWARM_NODES.map((node, idx) => {
          const Icon = node.icon;
          const msg = msgBySender.get(node.name);
          const isHumanGate = node.name === "Human Approval";
          const active = Boolean(msg) || (isHumanGate && execution?.status === "awaiting_approval");

          return (
            <motion.div
              key={node.name}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={`relative rounded-xl p-3.5 border transition ${
                active
                  ? "bg-slate-900/90 border-cyan-500/45 shadow-lg shadow-cyan-500/10"
                  : "bg-slate-950/60 border-slate-800/80"
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className={`w-9 h-9 rounded-lg bg-gradient-to-br ${node.color} flex items-center justify-center shrink-0`}>
                  <Icon className="w-4 h-4 text-white" />
                </div>
                {msg && (
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                    {msg.duration_ms}ms
                  </span>
                )}
              </div>
              <div className="mt-2.5">
                <div className="text-xs font-bold text-white flex items-center gap-1.5">
                  <span>{node.name}</span>
                  {idx < SWARM_NODES.length - 1 && (
                    <ArrowRight className="w-3 h-3 text-cyan-400 hidden lg:inline" />
                  )}
                </div>
                <div className="text-[11px] text-slate-400">{node.role}</div>
                {msg && (
                  <p className="mt-2 text-[11px] text-cyan-200/90 line-clamp-2 leading-snug">
                    {msg.rationale}
                  </p>
                )}
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
