import { AlertTriangle, ArrowUpRight, PackagePlus } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api/client";
import { GlassCard, LoadingState, Modal, StatusBadge } from "../components/common/UI";
import { useAuth } from "../context/AuthContext";
import type { InventoryItem, InventoryTransaction } from "../types";

export default function ResourcesPage() {
  const { canOperate } = useAuth();
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [transactions, setTransactions] = useState<InventoryTransaction[]>([]);
  const [lowOnly, setLowOnly] = useState(false);
  const [catFilter, setCatFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [adjustItem, setAdjustItem] = useState<InventoryItem | null>(null);
  const [qty, setQty] = useState("100");
  const [txType, setTxType] = useState<"restock" | "adjustment" | "release">("restock");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const [inv, txns] = await Promise.all([
        api.inventory.list({ low_stock_only: lowOnly, category: catFilter || undefined }),
        api.inventory.transactions(),
      ]);
      setItems(inv);
      setTransactions(txns);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [lowOnly, catFilter]);

  const handleAdjust = async () => {
    if (!adjustItem) return;
    setError("");
    try {
      await api.inventory.adjust(adjustItem.id, txType, Number(qty), notes);
      setAdjustItem(null);
      setNotes("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Transaction failed");
    }
  };

  if (loading) return <LoadingState />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Resource & Supply Management</h1>
          <p className="text-xs text-slate-400">Transactional inventory control across all 6 disaster relief supply categories</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={catFilter}
            onChange={(e) => setCatFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-xs text-white"
          >
            <option value="">All Categories</option>
            <option value="food_packages">Food Packages</option>
            <option value="drinking_water">Drinking Water</option>
            <option value="medicines">Medicines</option>
            <option value="first_aid_kits">First Aid Kits</option>
            <option value="blankets">Blankets</option>
            <option value="hygiene_kits">Hygiene Kits</option>
          </select>

          <button
            onClick={() => setLowOnly(!lowOnly)}
            className={`flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold border transition ${
              lowOnly
                ? "bg-orange-500/20 border-orange-500/45 text-orange-200"
                : "bg-slate-900 border-slate-700 text-slate-300"
            }`}
          >
            <AlertTriangle className="w-3.5 h-3.5" /> Low Stock Only
          </button>
        </div>
      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        {items.map((it) => {
          const pct = it.stock_quantity > 0 ? Math.round((it.available_quantity / it.stock_quantity) * 100) : 0;
          return (
            <GlassCard key={it.id} className="space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="text-[11px] text-cyan-300 font-medium">{it.warehouse_name}</div>
                  <h3 className="text-sm font-bold text-white">{it.item_name}</h3>
                </div>
                {it.is_low_stock ? <StatusBadge value="warning" /> : <StatusBadge value="operational" />}
              </div>

              <div className="grid grid-cols-3 gap-2 text-center text-xs">
                <div className="p-2 rounded-lg bg-slate-900/80">
                  <div className="text-[10px] text-slate-400">Total Stock</div>
                  <div className="font-bold text-white">{it.stock_quantity}</div>
                </div>
                <div className="p-2 rounded-lg bg-slate-900/80">
                  <div className="text-[10px] text-slate-400">Reserved</div>
                  <div className="font-bold text-orange-300">{it.reserved_quantity}</div>
                </div>
                <div className="p-2 rounded-lg bg-slate-900/80">
                  <div className="text-[10px] text-slate-400">Available</div>
                  <div className="font-bold text-emerald-300">{it.available_quantity}</div>
                </div>
              </div>

              <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                <div className="h-full bg-gradient-to-r from-blue-500 to-cyan-400" style={{ width: `${pct}%` }} />
              </div>

              {canOperate && (
                <button
                  onClick={() => {
                    setAdjustItem(it);
                    setError("");
                  }}
                  className="w-full flex items-center justify-center gap-1.5 py-2 rounded-xl bg-slate-800 hover:bg-blue-600/30 border border-slate-700 hover:border-cyan-500/40 text-xs font-semibold text-white transition"
                >
                  <PackagePlus className="w-3.5 h-3.5" /> Adjust / Restock
                </button>
              )}
            </GlassCard>
          );
        })}
      </div>

      <GlassCard className="space-y-3">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <ArrowUpRight className="w-4 h-4 text-cyan-400" /> Inventory Transaction Ledger
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-2 pr-3">Type</th>
                <th className="py-2 pr-3">Warehouse</th>
                <th className="py-2 pr-3">Delta</th>
                <th className="py-2 pr-3">Balance</th>
                <th className="py-2 pr-3">Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {transactions.slice(0, 15).map((tx) => (
                <tr key={tx.id}>
                  <td className="py-2 pr-3">
                    <StatusBadge value={tx.transaction_type} />
                  </td>
                  <td className="py-2 pr-3 text-slate-300">WH #{tx.warehouse_id}</td>
                  <td className={`py-2 pr-3 font-mono ${tx.quantity_delta >= 0 ? "text-emerald-300" : "text-orange-300"}`}>
                    {tx.quantity_delta >= 0 ? `+${tx.quantity_delta}` : tx.quantity_delta}
                  </td>
                  <td className="py-2 pr-3 font-mono text-white">{tx.balance_after}</td>
                  <td className="py-2 pr-3 text-slate-400">{tx.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlassCard>

      <Modal open={Boolean(adjustItem)} title={`Adjust Inventory: ${adjustItem?.item_name || ""}`} onClose={() => setAdjustItem(null)}>
        <div className="space-y-3 text-xs">
          {error && <div className="p-2.5 rounded-lg bg-red-500/20 text-red-200">{error}</div>}
          <div>
            <label className="block text-slate-300 mb-1">Transaction Type</label>
            <select
              value={txType}
              onChange={(e) => setTxType(e.target.value as "restock" | "adjustment" | "release")}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
            >
              <option value="restock">Restock (+Stock)</option>
              <option value="adjustment">Write-off / Adjustment (-Stock)</option>
              <option value="release">Release Reservation</option>
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Quantity</label>
            <input
              type="number"
              min={1}
              value={qty}
              onChange={(e) => setQty(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>
          <div>
            <label className="block text-slate-300 mb-1">Notes</label>
            <input
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Reason for inventory transaction..."
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>
          <button onClick={handleAdjust} className="w-full py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-semibold">
            Commit Transaction
          </button>
        </div>
      </Modal>
    </div>
  );
}
