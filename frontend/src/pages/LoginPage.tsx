import { Activity, Lock, Mail, ShieldAlert, User } from "lucide-react";
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("admin@resq.ai");
  const [password, setPassword] = useState("ResqAdmin!2026");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register(email, fullName, password);
      }
      navigate("/app/overview");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  };

  const quickFill = (e: string, p: string) => {
    setMode("login");
    setEmail(e);
    setPassword(p);
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="glass-panel rounded-3xl p-8 w-full max-w-md space-y-6 border border-cyan-500/25">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-gradient-to-br from-blue-600 via-cyan-500 to-orange-500 flex items-center justify-center shadow-lg shadow-cyan-500/25">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">RESQ AI Command Access</h1>
          <p className="text-xs text-slate-400">Role-Based JWT Authentication · Decision-Support Platform</p>
        </div>

        <div className="flex rounded-xl bg-slate-900/90 p-1 border border-slate-800">
          <button
            type="button"
            onClick={() => setMode("login")}
            className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition ${
              mode === "login" ? "bg-blue-600 text-white" : "text-slate-400 hover:text-white"
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => setMode("register")}
            className={`flex-1 py-1.5 rounded-lg text-xs font-semibold transition ${
              mode === "register" ? "bg-blue-600 text-white" : "text-slate-400 hover:text-white"
            }`}
          >
            Register Viewer
          </button>
        </div>

        {error && (
          <div className="flex items-center gap-2 p-3 rounded-xl bg-red-500/15 border border-red-500/35 text-red-200 text-xs">
            <ShieldAlert className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Full Name</label>
              <div className="relative">
                <User className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                <input
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full bg-slate-900/90 border border-slate-700 rounded-xl pl-9 pr-3 py-2 text-sm text-white outline-none focus:border-cyan-500"
                  placeholder="Duty Operator"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Email</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-slate-900/90 border border-slate-700 rounded-xl pl-9 pr-3 py-2 text-sm text-white outline-none focus:border-cyan-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-900/90 border border-slate-700 rounded-xl pl-9 pr-3 py-2 text-sm text-white outline-none focus:border-cyan-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold text-sm shadow-lg shadow-cyan-500/20 hover:brightness-110 transition disabled:opacity-50"
          >
            {submitting ? "Authenticating..." : mode === "login" ? "Enter Command Center" : "Create Account"}
          </button>
        </form>

        <div className="pt-3 border-t border-slate-800 space-y-2">
          <div className="text-[11px] text-slate-400 text-center">Demo Role Presets</div>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => quickFill("admin@resq.ai", "ResqAdmin!2026")}
              className="py-1.5 rounded-lg bg-slate-900 border border-slate-700 hover:border-cyan-500/40 text-[11px] text-cyan-300"
            >
              Admin
            </button>
            <button
              type="button"
              onClick={() => quickFill("operator@resq.ai", "ResqOps!2026")}
              className="py-1.5 rounded-lg bg-slate-900 border border-slate-700 hover:border-cyan-500/40 text-[11px] text-blue-300"
            >
              Coordinator
            </button>
            <button
              type="button"
              onClick={() => quickFill("viewer@resq.ai", "ResqView!2026")}
              className="py-1.5 rounded-lg bg-slate-900 border border-slate-700 hover:border-cyan-500/40 text-[11px] text-slate-300"
            >
              Viewer
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
