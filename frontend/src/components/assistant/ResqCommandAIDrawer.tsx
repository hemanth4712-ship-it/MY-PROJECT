import { Bot, Database, Send, Sparkles, X } from "lucide-react";
import { useState } from "react";
import { api } from "../../api/client";

interface ChatMsg {
  role: "user" | "assistant";
  content: string;
  used_tools?: string[];
  provider?: string;
}

const QUICK_PROMPTS = [
  "What are the highest-priority emergency requests?",
  "Which warehouse has available drinking water?",
  "Which supplies are running low?",
  "How many vehicles are available?",
  "What deliveries are pending?",
  "Generate an emergency operation summary.",
  "Explain the latest agent decisions.",
];

export function ResqCommandAIDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      role: "assistant",
      content:
        "RESQ COMMAND AI online. Ask about live emergencies, warehouse stock, fleet availability, pending approvals, or recent 7-agent decisions. Every answer is grounded strictly in database queries.",
      provider: "Verified DB Tool Engine",
    },
  ]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  if (!open) return null;

  const sendMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;
    const nextHistory = [...messages, { role: "user" as const, content: trimmed }];
    setMessages(nextHistory);
    setInput("");
    setSending(true);
    try {
      const res = await api.assistant.chat(
        trimmed,
        nextHistory.map((m) => ({ role: m.role, content: m.content }))
      );
      setMessages([
        ...nextHistory,
        {
          role: "assistant",
          content: res.reply,
          used_tools: res.used_tools,
          provider: res.provider,
        },
      ]);
    } catch (err) {
      setMessages([
        ...nextHistory,
        {
          role: "assistant",
          content: `Error querying RESQ Command AI: ${err instanceof Error ? err.message : "Unknown error"}`,
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="fixed inset-y-0 right-0 z-50 w-full max-w-md glass-panel border-l border-cyan-500/30 flex flex-col shadow-2xl">
      <div className="p-4 border-b border-slate-800/90 flex items-center justify-between bg-[#070d20]/90">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 to-cyan-500 flex items-center justify-center shadow-lg shadow-cyan-500/20">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white tracking-wide">RESQ COMMAND AI</h3>
            <p className="text-[11px] text-cyan-300 flex items-center gap-1">
              <Database className="w-3 h-3" /> Grounded Operational Assistant
            </p>
          </div>
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
          aria-label="Close RESQ Command AI"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <div className="px-4 py-2.5 border-b border-slate-800/70 flex gap-1.5 overflow-x-auto">
        {QUICK_PROMPTS.map((q) => (
          <button
            key={q}
            onClick={() => sendMessage(q)}
            className="shrink-0 text-[11px] px-2.5 py-1 rounded-full bg-slate-800/90 hover:bg-cyan-500/20 border border-slate-700 hover:border-cyan-500/40 text-slate-300 hover:text-cyan-200 transition"
          >
            {q}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.map((m, idx) => (
          <div key={idx} className={`flex flex-col ${m.role === "user" ? "items-end" : "items-start"}`}>
            <div
              className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 text-xs leading-relaxed whitespace-pre-wrap ${
                m.role === "user"
                  ? "bg-blue-600/90 text-white"
                  : "bg-slate-900/90 border border-slate-800 text-slate-200"
              }`}
            >
              {m.content}
            </div>
            {m.used_tools && m.used_tools.length > 0 && (
              <div className="mt-1 flex flex-wrap gap-1 items-center text-[10px] text-slate-400">
                <Sparkles className="w-3 h-3 text-cyan-400" />
                <span>Tools: {m.used_tools.join(", ")}</span>
                {m.provider && <span>· {m.provider}</span>}
              </div>
            )}
          </div>
        ))}
        {sending && <div className="text-xs text-cyan-300 animate-pulse">Querying database tools...</div>}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage(input);
        }}
        className="p-3 border-t border-slate-800 flex items-center gap-2 bg-[#060b1b]"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask RESQ Command AI..."
          className="flex-1 bg-slate-900/90 border border-slate-700 focus:border-cyan-500 rounded-xl px-3.5 py-2 text-sm text-white outline-none"
        />
        <button
          type="submit"
          disabled={sending || !input.trim()}
          className="p-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white disabled:opacity-40 hover:brightness-110 transition"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
