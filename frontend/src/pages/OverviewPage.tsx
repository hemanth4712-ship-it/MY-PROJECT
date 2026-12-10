import {
  AlertTriangle,
  Boxes,
  CheckCircle2,
  Clock,
  Cpu,
  Flame,
  RefreshCw,
  Truck,
  Warehouse,
} from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import { GlassCard, LoadingState, StatusBadge } from "../components/common/UI";
import type { AnalyticsChartsData } from "../types";

const PIE_COLORS = ["#06b6d4", "#2563eb", "#f97316", "#10b981"];

export default function OverviewPage() {
  const navigate = useNavigate();
  const [data, setData] = useState<AnalyticsChartsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.analytics.charts();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load overview");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading && !data) return <LoadingState />;
  if (error) return <div className="p-4 rounded-xl bg-red-500/15 border border-red-500/35 text-red-200 text-sm">{error}</div>;
  if (!data) return null;

  const k = data.kpis;
  const kpiCards = [
    { label: "Total Emergencies", value: k.total_emergencies, icon: AlertTriangle, accent: "text-blue-400" },
    { label: "Critical Requests", value: k.critical_emergencies, icon: Flame, accent: "text-red-400" },
    { label: "Pending Approvals", value: k.pending_approvals, icon: Clock, accent: "text-orange-400" },
    { label: "Active Deliveries", value: k.active_deliveries, icon: Truck, accent: "text-cyan-400" },
    { label: "Available Warehouses", value: k.available_warehouses, icon: Warehouse, accent: "text-emerald-400" },
    { label: "Total Supplies", value: k.total_available_supplies.toLocaleString(), icon: Boxes, accent: "text-cyan-300" },
    { label: "Available Vehicles", value: k.available_vehicles, icon: Truck, accent: "text-blue-300" },
    { label: "Completed Deliveries", value: k.completed_deliveries, icon: CheckCircle2, accent: "text-emerald-300" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Command Center Overview</h1>
          <p className="text-xs text-slate-400">Live metrics synchronized directly from PostgreSQL operations & simulation state</p>
        </div>
        <button
          onClick={load}
          className="flex items-center gap-2 px-3.5 py-2 rounded-xl glass-panel hover:border-cyan-500/40 text-xs font-semibold text-cyan-200 transition"
        >
          <RefreshCw className="w-3.5 h-3.5" /> Refresh Telemetry
        </button>
      </div>

      {/* 8 KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {kpiCards.map((c) => {
          const Icon = c.icon;
          return (
            <GlassCard key={c.label} className="glass-panel-hover p-4">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">{c.label}</span>
                <Icon className={`w-4 h-4 ${c.accent}`} />
              </div>
              <div className="text-2xl font-bold text-white mt-2">{c.value}</div>
            </GlassCard>
          );
        })}
      </div>

      {/* Charts Grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2">
          <h2 className="text-sm font-bold text-white mb-4">Supply Distribution Across Categories</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.supply_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
                <Bar dataKey="available" name="Available" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                <Bar dataKey="reserved" name="Reserved" fill="#f97316" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-bold text-white mb-4">Fleet Availability</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data.vehicle_utilization} dataKey="count" nameKey="status" innerRadius={50} outerRadius={82} paddingAngle={4}>
                  {data.vehicle_utilization.map((_entry, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>
      </div>

      {/* Emergency Trends + Feeds */}
      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <Cpu className="w-4 h-4 text-cyan-400" /> AI Agent Activity Feed
            </h2>
            <button onClick={() => navigate("/app/agents")} className="text-xs text-cyan-300 hover:underline">
              Open Network
            </button>
          </div>
          {data.recent_executions.length === 0 ? (
            <p className="text-xs text-slate-400 py-6 text-center">
              No agent executions yet. Trigger an orchestration in Emergency Operations or Live Simulation.
            </p>
          ) : (
            <div className="space-y-2.5">
              {data.recent_executions.map((ex) => (
                <div key={ex.execution_uuid} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-mono text-cyan-300">{ex.execution_uuid}</span>
                    <StatusBadge value={ex.status} />
                  </div>
                  <p className="text-xs text-slate-300">{ex.summary}</p>
                </div>
              ))}
            </div>
          )}
        </GlassCard>

        <GlassCard>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Recent Operational Alerts</h2>
            <button onClick={() => navigate("/app/notifications")} className="text-xs text-cyan-300 hover:underline">
              View All
            </button>
          </div>
          <div className="space-y-2.5">
            {data.recent_alerts.map((al) => (
              <div key={al.id} className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold text-white">{al.title}</span>
                  <StatusBadge value={al.severity} />
                </div>
                <p className="text-xs text-slate-400">{al.message}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>
    </div>
  );
}
