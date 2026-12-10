import { motion } from "framer-motion";
import {
  Activity,
  ArrowRight,
  Bot,
  CloudRain,
  Compass,
  Cpu,
  Layers,
  Package,
  PlayCircle,
  ShieldCheck,
  Truck,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

const AGENTS = [
  { name: "Weather Intelligence", desc: "Monitors rainfall, wind gusts & threshold alerts.", icon: CloudRain },
  { name: "Emergency Analyst", desc: "Evaluates affected population & recommends priority.", icon: Activity },
  { name: "Resource Intelligence", desc: "Audits warehouse stock & prevents over-allocation.", icon: Package },
  { name: "Fleet Intelligence", desc: "Matches vehicle capacity & monitors transit state.", icon: Truck },
  { name: "Route Intelligence", desc: "Computes detours around verified road closures.", icon: Compass },
  { name: "Logistics Coordinator", desc: "Synthesizes complete relief delivery proposals.", icon: Layers },
  { name: "Central Orchestrator", desc: "Resolves conflicts & gates dispatch on human sign-off.", icon: Cpu },
];

export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-[#050814] text-slate-100 overflow-x-hidden">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-slate-800/70 bg-[#050814]/85 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 via-cyan-500 to-orange-500 flex items-center justify-center">
              <Activity className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-bold text-lg tracking-wider text-white">RESQ AI</span>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => navigate("/login")}
              className="px-4 py-2 rounded-xl text-sm font-medium text-slate-300 hover:text-white transition"
            >
              Sign In
            </button>
            <button
              onClick={() => navigate("/app/overview")}
              className="px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-blue-600 to-cyan-500 text-white shadow-lg shadow-cyan-500/20 hover:brightness-110 transition"
            >
              Command Center
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-6 pt-16 pb-20 grid lg:grid-cols-2 gap-12 items-center">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="space-y-6"
        >
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-300 text-xs font-semibold">
            <ShieldCheck className="w-4 h-4 text-orange-400" />
            <span>Autonomous Disaster Response & Supply Chain Swarm</span>
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-white leading-[1.08]">
            One Network.{" "}
            <span className="bg-gradient-to-r from-blue-400 via-cyan-300 to-orange-400 bg-clip-text text-transparent">
              Multiple AI Agents.
            </span>{" "}
            Faster Relief.
          </h1>
          <p className="text-slate-300 text-base sm:text-lg leading-relaxed max-w-xl">
            RESQ AI coordinates 7 specialized decision-support agents across emergency triage, transactional warehouse
            inventory, fleet capacity matching, and closure-aware OpenStreetMap routing — with mandatory human approval
            before every dispatch.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <button
              onClick={() => navigate("/app/overview")}
              className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold text-sm shadow-xl shadow-cyan-500/25 hover:brightness-110 transition"
            >
              <span>Launch Command Center</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            <button
              onClick={() => navigate("/app/simulation")}
              className="flex items-center gap-2 px-6 py-3 rounded-xl glass-panel border border-orange-500/40 text-orange-200 hover:bg-orange-500/15 font-semibold text-sm transition"
            >
              <PlayCircle className="w-4 h-4 text-orange-400" />
              <span>Run Disaster Simulation</span>
            </button>
          </div>
        </motion.div>

        {/* Animated Network Visualization */}
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6 }}
          className="glass-panel rounded-3xl p-6 border border-cyan-500/25 relative overflow-hidden"
        >
          <div className="text-xs font-mono text-cyan-300 mb-3 flex items-center justify-between">
            <span>LIVE SWARM TOPOLOGY // 7-AGENT PIPELINE</span>
            <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300">HUMAN GATED</span>
          </div>
          <svg viewBox="0 0 520 320" className="w-full h-auto">
            <defs>
              <linearGradient id="resqLine" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor="#2563eb" />
                <stop offset="55%" stopColor="#06b6d4" />
                <stop offset="100%" stopColor="#f97316" />
              </linearGradient>
            </defs>
            {/* Edges */}
            {[
              [80, 70, 260, 160],
              [80, 160, 260, 160],
              [80, 250, 260, 160],
              [440, 70, 260, 160],
              [440, 160, 260, 160],
              [440, 250, 260, 160],
              [260, 160, 260, 280],
            ].map(([x1, y1, x2, y2], idx) => (
              <motion.line
                key={idx}
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke="url(#resqLine)"
                strokeWidth="2"
                strokeDasharray="6 6"
                initial={{ strokeDashoffset: 24 }}
                animate={{ strokeDashoffset: 0 }}
                transition={{ repeat: Infinity, duration: 2.2, ease: "linear" }}
              />
            ))}
            {/* Outer 6 Agent Nodes */}
            {[
              { x: 80, y: 70, label: "1. Weather", color: "#06b6d4" },
              { x: 80, y: 160, label: "2. Emergency", color: "#f97316" },
              { x: 80, y: 250, label: "3. Resource", color: "#10b981" },
              { x: 440, y: 70, label: "4. Fleet", color: "#3b82f6" },
              { x: 440, y: 160, label: "5. Route", color: "#22d3ee" },
              { x: 440, y: 250, label: "6. Logistics", color: "#a855f7" },
            ].map((n) => (
              <g key={n.label}>
                <circle cx={n.x} cy={n.y} r="24" fill="#0b132b" stroke={n.color} strokeWidth="2.5" />
                <text x={n.x} y={n.y + 40} textAnchor="middle" fill="#cbd5e1" fontSize="11" fontWeight="600">
                  {n.label}
                </text>
              </g>
            ))}
            {/* Central Orchestrator */}
            <circle cx="260" cy="160" r="36" fill="#0f172a" stroke="#06b6d4" strokeWidth="3" />
            <text x="260" y="156" textAnchor="middle" fill="#ffffff" fontSize="11" fontWeight="700">
              7. CENTRAL
            </text>
            <text x="260" y="170" textAnchor="middle" fill="#67e8f9" fontSize="10" fontWeight="600">
              ORCHESTRATOR
            </text>
            {/* Human Approval */}
            <rect x="190" y="258" width="140" height="36" rx="10" fill="#1e293b" stroke="#f97316" strokeWidth="2" />
            <text x="260" y="280" textAnchor="middle" fill="#fed7aa" fontSize="11" fontWeight="700">
              HUMAN APPROVAL GATE
            </text>
          </svg>
        </motion.div>
      </section>

      {/* 7 AI Agents Overview */}
      <section className="max-w-7xl mx-auto px-6 py-16 border-t border-slate-800/70">
        <div className="mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">Seven Specialized AI Agents</h2>
          <p className="text-slate-400 text-sm mt-1">
            Structured JSON messaging with execution IDs, automatic retries, and full auditability.
          </p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {AGENTS.map((a) => {
            const Icon = a.icon;
            return (
              <div key={a.name} className="glass-panel glass-panel-hover rounded-2xl p-5 space-y-3">
                <div className="w-10 h-10 rounded-xl bg-blue-600/20 border border-cyan-500/30 flex items-center justify-center">
                  <Icon className="w-5 h-5 text-cyan-300" />
                </div>
                <h3 className="text-sm font-bold text-white">{a.name}</h3>
                <p className="text-xs text-slate-400 leading-relaxed">{a.desc}</p>
              </div>
            );
          })}
          <div className="glass-panel rounded-2xl p-5 space-y-3 border border-orange-500/35">
            <div className="w-10 h-10 rounded-xl bg-orange-500/20 border border-orange-500/40 flex items-center justify-center">
              <Bot className="w-5 h-5 text-orange-300" />
            </div>
            <h3 className="text-sm font-bold text-white">RESQ Command AI</h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Conversational operations copilot backed by Gemini & live PostgreSQL tool queries.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-7xl mx-auto px-6 py-14 border-t border-slate-800/70">
        <h2 className="text-2xl font-bold text-white mb-6">End-to-End Relief Pipeline</h2>
        <div className="grid sm:grid-cols-3 lg:grid-cols-7 gap-3 text-center">
          {[
            "Emergency Request",
            "Weather & Triage",
            "Warehouse Stock",
            "Vehicle Match",
            "Closure-Safe Route",
            "Human Approval",
            "Monitored Delivery",
          ].map((step, i) => (
            <div key={step} className="glass-panel rounded-xl p-4">
              <div className="text-xs font-mono text-cyan-400 mb-1">0{i + 1}</div>
              <div className="text-xs font-semibold text-white">{step}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
