import { Shield, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { AuditLogItem, User } from "../types";

export default function SettingsPage() {
  const { user, isAdmin, canOperate } = useAuth();
  const [sys, setSys] = useState<Record<string, unknown>>({});
  const [users, setUsers] = useState<User[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const s = await api.settings.system();
      setSys(s);
      if (isAdmin) {
        setUsers(await api.auth.users());
      }
      if (canOperate) {
        setAuditLogs(await api.settings.auditLogs());
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [isAdmin, canOperate]);

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">System Settings & Governance</h1>
        <p className="text-xs text-slate-400">Role-based access control, AI integration status, and immutable security audit trail</p>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <GlassCard className="space-y-2">
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <Shield className="w-4 h-4 text-cyan-400" /> Active Session Profile
          </h2>
          <div className="text-xs text-slate-300 space-y-1">
            <div>Operator: <strong className="text-white">{user?.full_name}</strong></div>
            <div>Email: <span className="font-mono text-cyan-300">{user?.email}</span></div>
            <div>Role: <StatusBadge value={user?.role || "viewer"} /></div>
          </div>
        </GlassCard>

        <GlassCard className="space-y-2">
          <h2 className="text-sm font-bold text-white">Backend Integration & Guardrails</h2>
          <div className="grid grid-cols-2 gap-2 text-xs text-slate-300">
            <div>DB Engine: <strong className="text-cyan-300 uppercase">{String(sys.database_backend)}</strong></div>
            <div>Gemini API: <strong className="text-white">{sys.gemini_configured ? "Connected" : "Fallback Mode"}</strong></div>
            <div>OpenWeather: <strong className="text-white">{sys.openweather_configured ? "Connected" : "Telemetry Baseline"}</strong></div>
            <div>Human Gate: <strong className="text-emerald-300">Enforced</strong></div>
          </div>
        </GlassCard>
      </div>

      {isAdmin && (
        <GlassCard className="space-y-3">
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <Users className="w-4 h-4 text-cyan-400" /> User Role Management (Admin Only)
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2 pr-3">Name</th>
                  <th className="py-2 pr-3">Email</th>
                  <th className="py-2 pr-3">Role</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="py-2 pr-3 text-white">{u.full_name}</td>
                    <td className="py-2 pr-3 font-mono text-cyan-300">{u.email}</td>
                    <td className="py-2 pr-3">
                      <select
                        value={u.role}
                        onChange={async (e) => {
                          await api.auth.updateRole(u.id, e.target.value);
                          await load();
                        }}
                        className="bg-slate-900 border border-slate-700 rounded-lg px-2 py-1 text-white"
                      >
                        <option value="admin">admin</option>
                        <option value="coordinator">coordinator</option>
                        <option value="viewer">viewer</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </GlassCard>
      )}

      {canOperate && (
        <GlassCard className="space-y-3">
          <h2 className="text-sm font-bold text-white">Security & Operational Audit Logs</h2>
          <div className="max-h-72 overflow-y-auto space-y-1.5 text-xs">
            {auditLogs.slice(0, 30).map((log) => (
              <div key={log.id} className="p-2.5 rounded-lg bg-slate-900/80 border border-slate-800 flex flex-wrap justify-between gap-2">
                <div>
                  <span className="font-mono text-cyan-300 font-semibold">{log.action}</span>{" "}
                  <span className="text-slate-400">on {log.resource_type} #{log.resource_id || "-"}</span>{" "}
                  <span className="text-slate-300">by {log.actor_email}</span>
                </div>
                <span className="text-[10px] text-slate-500">{new Date(log.created_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        </GlassCard>
      )}
    </div>
  );
}
