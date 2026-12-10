import { Download, FileSpreadsheet, FileText } from "lucide-react";
import { useEffect, useState } from "react";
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
import { GlassCard, LoadingState } from "../components/common/UI";
import type { AnalyticsChartsData } from "../types";

const COLORS = ["#06b6d4", "#2563eb", "#f97316", "#10b981", "#a855f7", "#eab308"];

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsChartsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.analytics
      .charts()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState />;
  if (!data) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Analytics & Reporting</h1>
          <p className="text-xs text-slate-400">Operational performance charts and exportable CSV / PDF reports</p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => api.analytics.downloadCsv()}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl glass-panel hover:border-cyan-500/40 text-xs font-semibold text-cyan-200"
          >
            <FileSpreadsheet className="w-4 h-4" /> Export CSV
          </button>
          <button
            onClick={() => api.analytics.downloadPdf()}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-semibold"
          >
            <FileText className="w-4 h-4" /> Export PDF <Download className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <GlassCard>
          <h2 className="text-sm font-bold text-white mb-4">Emergency Breakdown by Category</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.emergency_trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
                <Bar dataKey="critical" stackId="a" fill="#ef4444" />
                <Bar dataKey="high" stackId="a" fill="#f97316" />
                <Bar dataKey="medium" stackId="a" fill="#06b6d4" />
                <Bar dataKey="low" stackId="a" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-bold text-white mb-4">Supply Allocation & Available Stock</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.supply_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
                <Bar dataKey="available" fill="#10b981" />
                <Bar dataKey="reserved" fill="#f97316" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-bold text-white mb-4">Delivery Completion Status</h2>
          <div className="h-64">
            {data.delivery_performance.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                No deliveries recorded yet.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data.delivery_performance} dataKey="count" nameKey="status" innerRadius={48} outerRadius={84} paddingAngle={4}>
                    {data.delivery_performance.map((_e, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-bold text-white mb-4">AI Agent Execution Latency (Avg ms)</h2>
          <div className="h-64">
            {data.agent_performance.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                Run an AI Agent orchestration to measure per-agent performance.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.agent_performance}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="agent" stroke="#94a3b8" fontSize={10} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#0a1024", borderColor: "#06b6d4", fontSize: 12 }} />
                  <Bar dataKey="avg_ms" name="Avg ms" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </GlassCard>
      </div>
    </div>
  );
}
