import { Loader2, X } from "lucide-react";
import type { ReactNode } from "react";

export function GlassCard({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return <div className={`glass-panel rounded-2xl p-5 ${className}`}>{children}</div>;
}

const badgeColors: Record<string, string> = {
  critical: "bg-red-500/15 text-red-300 border-red-500/35",
  high: "bg-orange-500/15 text-orange-300 border-orange-500/35",
  medium: "bg-amber-500/15 text-amber-300 border-amber-500/35",
  low: "bg-sky-500/15 text-sky-300 border-sky-500/35",
  operational: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  available: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  delivered: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  resolved: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  completed: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  success: "bg-emerald-500/15 text-emerald-300 border-emerald-500/35",
  in_transit: "bg-cyan-500/15 text-cyan-300 border-cyan-500/35",
  executing: "bg-cyan-500/15 text-cyan-300 border-cyan-500/35",
  assigned: "bg-blue-500/15 text-blue-300 border-blue-500/35",
  dispatched: "bg-blue-500/15 text-blue-300 border-blue-500/35",
  awaiting_approval: "bg-orange-500/15 text-orange-300 border-orange-500/35",
  pending_approval: "bg-orange-500/15 text-orange-300 border-orange-500/35",
  warning: "bg-amber-500/15 text-amber-300 border-amber-500/35",
  paused: "bg-amber-500/15 text-amber-300 border-amber-500/35",
  open: "bg-blue-500/15 text-blue-300 border-blue-500/35",
  rejected: "bg-red-500/15 text-red-300 border-red-500/35",
  failed: "bg-red-500/15 text-red-300 border-red-500/35",
  offline: "bg-slate-600/25 text-slate-300 border-slate-500/35",
  maintenance: "bg-slate-600/25 text-slate-300 border-slate-500/35",
  info: "bg-cyan-500/15 text-cyan-300 border-cyan-500/35",
};

export function StatusBadge({ value }: { value: string }) {
  const key = value.toLowerCase();
  const cls = badgeColors[key] || "bg-slate-700/40 text-slate-200 border-slate-600/40";
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold border uppercase tracking-wide ${cls}`}>
      {value.replace(/_/g, " ")}
    </span>
  );
}

export function ProvenanceBadge({ simulated, label }: { simulated?: boolean; label?: string }) {
  if (simulated) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-medium bg-orange-500/15 text-orange-300 border border-orange-500/35">
        {label || "Simulated Data"}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-medium bg-cyan-500/15 text-cyan-300 border border-cyan-500/35">
      {label || "Verified DB"}
    </span>
  );
}

export function LoadingState({ message = "Synchronizing command telemetry..." }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-slate-400 gap-3">
      <Loader2 className="w-7 h-7 animate-spin text-cyan-400" />
      <p className="text-sm">{message}</p>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="glass-panel rounded-2xl p-10 text-center space-y-3">
      <h3 className="text-lg font-semibold text-white">{title}</h3>
      <p className="text-sm text-slate-400 max-w-md mx-auto">{description}</p>
      {action && <div className="pt-2">{action}</div>}
    </div>
  );
}

export function Modal({
  open,
  title,
  onClose,
  children,
}: {
  open: boolean;
  title: string;
  onClose: () => void;
  children: ReactNode;
}) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 backdrop-blur-sm p-4">
      <div className="glass-panel rounded-2xl w-full max-w-xl max-h-[90vh] overflow-y-auto p-6 space-y-4 border border-cyan-500/30">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3">
          <h3 className="text-lg font-bold text-white">{title}</h3>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800/70 transition"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}
