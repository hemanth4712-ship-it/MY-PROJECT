import { Bell, CheckCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { EmptyState, GlassCard, LoadingState, StatusBadge } from "../components/common/UI";
import type { NotificationItem } from "../types";

export default function NotificationsPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      setItems(await api.notifications.list());
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Notifications & Operational Alerts</h1>
          <p className="text-xs text-slate-400">Weather warnings, low-stock alerts, AI human-approval requests, and delivery updates</p>
        </div>
        <button
          onClick={async () => {
            await api.notifications.markAllRead();
            await load();
          }}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl glass-panel hover:border-cyan-500/40 text-xs font-semibold text-cyan-200"
        >
          <CheckCheck className="w-4 h-4" /> Mark All Read
        </button>
      </div>

      {items.length === 0 ? (
        <EmptyState title="All caught up" description="No operational notifications recorded." />
      ) : (
        <div className="space-y-3">
          {items.map((n) => (
            <GlassCard
              key={n.id}
              className={`flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
                !n.is_read ? "border-cyan-500/40" : "opacity-75"
              }`}
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <Bell className="w-4 h-4 text-cyan-400" />
                  <span className="text-sm font-bold text-white">{n.title}</span>
                  <StatusBadge value={n.severity} />
                  <span className="text-[10px] uppercase text-slate-400">{n.category}</span>
                </div>
                <p className="text-xs text-slate-300">{n.message}</p>
                <div className="text-[10px] text-slate-500">{new Date(n.created_at).toLocaleString()}</div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                {n.link_path && (
                  <button
                    onClick={() => navigate(n.link_path!)}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-cyan-200"
                  >
                    Open
                  </button>
                )}
                {!n.is_read && (
                  <button
                    onClick={async () => {
                      await api.notifications.markRead(n.id);
                      await load();
                    }}
                    className="px-3 py-1.5 rounded-lg bg-blue-600/25 border border-blue-500/35 text-xs text-blue-200"
                  >
                    Mark Read
                  </button>
                )}
              </div>
            </GlassCard>
          ))}
        </div>
      )}
    </div>
  );
}
