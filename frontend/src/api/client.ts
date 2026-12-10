import type {
  AgentExecution,
  AnalyticsChartsData,
  AuditLogItem,
  DeliveryOrder,
  EmergencyRequest,
  InventoryItem,
  InventoryTransaction,
  NotificationItem,
  OverviewKPIs,
  RoadClosure,
  RoutePlan,
  SimulationScenario,
  SimulationSession,
  TokenResponse,
  User,
  Vehicle,
  VehicleHistory,
  Warehouse,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";
const TOKEN_KEY = "resq_ai_token";

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (res.status === 204) {
    return undefined as T;
  }
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errBody.detail || `Request failed (${res.status})`);
  }
  return (await res.json()) as T;
}

async function downloadFile(path: string, filename: string): Promise<void> {
  const token = getStoredToken();
  const res = await fetch(`${API_BASE}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`Export failed (${res.status})`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export const api = {
  auth: {
    login: (email: string, password: string) =>
      request<TokenResponse>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
    register: (email: string, full_name: string, password: string) =>
      request<TokenResponse>("/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, full_name, password }),
      }),
    me: () => request<User>("/auth/me"),
    users: () => request<User[]>("/auth/users"),
    updateRole: (userId: number, role: string, is_active?: boolean) =>
      request<User>(`/auth/users/${userId}/role`, {
        method: "PATCH",
        body: JSON.stringify({ role, is_active }),
      }),
  },
  emergencies: {
    list: (params?: { search?: string; status?: string; priority?: string; category?: string }) => {
      const qs = new URLSearchParams();
      if (params?.search) qs.set("search", params.search);
      if (params?.status) qs.set("status", params.status);
      if (params?.priority) qs.set("priority", params.priority);
      if (params?.category) qs.set("category", params.category);
      const q = qs.toString();
      return request<EmergencyRequest[]>(`/emergencies${q ? `?${q}` : ""}`);
    },
    get: (id: number) => request<EmergencyRequest>(`/emergencies/${id}`),
    create: (payload: Partial<EmergencyRequest>) =>
      request<EmergencyRequest>("/emergencies", { method: "POST", body: JSON.stringify(payload) }),
    update: (id: number, payload: Partial<EmergencyRequest>) =>
      request<EmergencyRequest>(`/emergencies/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
    remove: (id: number) => request<void>(`/emergencies/${id}`, { method: "DELETE" }),
    analyze: (id: number) => request<AgentExecution>(`/emergencies/${id}/analyze`, { method: "POST" }),
    deliveries: (id: number) => request<DeliveryOrder[]>(`/emergencies/${id}/deliveries`),
  },
  warehouses: {
    list: () => request<Warehouse[]>("/warehouses"),
    create: (payload: Partial<Warehouse>) =>
      request<Warehouse>("/warehouses", { method: "POST", body: JSON.stringify(payload) }),
    update: (id: number, payload: Partial<Warehouse>) =>
      request<Warehouse>(`/warehouses/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
    inventory: (id: number) => request<InventoryItem[]>(`/warehouses/${id}/inventory`),
  },
  inventory: {
    list: (params?: { warehouse_id?: number; category?: string; low_stock_only?: boolean }) => {
      const qs = new URLSearchParams();
      if (params?.warehouse_id) qs.set("warehouse_id", String(params.warehouse_id));
      if (params?.category) qs.set("category", params.category);
      if (params?.low_stock_only) qs.set("low_stock_only", "true");
      const q = qs.toString();
      return request<InventoryItem[]>(`/inventory${q ? `?${q}` : ""}`);
    },
    adjust: (itemId: number, transaction_type: "restock" | "adjustment" | "release", quantity: number, notes: string) =>
      request<InventoryItem>(`/inventory/${itemId}/adjust`, {
        method: "POST",
        body: JSON.stringify({ transaction_type, quantity, notes }),
      }),
    allocate: (inventory_item_id: number, quantity: number, notes: string) =>
      request<InventoryItem>("/inventory/allocate", {
        method: "POST",
        body: JSON.stringify({ inventory_item_id, quantity, notes }),
      }),
    transactions: () => request<InventoryTransaction[]>("/inventory/transactions"),
  },
  vehicles: {
    list: () => request<Vehicle[]>("/vehicles"),
    create: (payload: Partial<Vehicle>) =>
      request<Vehicle>("/vehicles", { method: "POST", body: JSON.stringify(payload) }),
    update: (id: number, payload: Partial<Vehicle>) =>
      request<Vehicle>(`/vehicles/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
    history: (id: number) => request<VehicleHistory[]>(`/vehicles/${id}/history`),
  },
  deliveries: {
    list: (status?: string) =>
      request<DeliveryOrder[]>(`/deliveries${status ? `?status=${encodeURIComponent(status)}` : ""}`),
    approve: (id: number, notes = "") =>
      request<DeliveryOrder>(`/deliveries/${id}/approve`, { method: "POST", body: JSON.stringify({ notes }) }),
    reject: (id: number, notes = "") =>
      request<DeliveryOrder>(`/deliveries/${id}/reject`, { method: "POST", body: JSON.stringify({ notes }) }),
    advance: (id: number) => request<DeliveryOrder>(`/deliveries/${id}/advance`, { method: "POST" }),
  },
  agents: {
    executions: () => request<AgentExecution[]>("/agents/executions"),
    orchestrate: (emergencyId: number) =>
      request<AgentExecution>(`/agents/orchestrate/${emergencyId}`, { method: "POST" }),
    retry: (executionId: number) =>
      request<AgentExecution>(`/agents/executions/${executionId}/retry`, { method: "POST" }),
    weatherCheck: (latitude = 13.0827, longitude = 80.2707, location_name = "Chennai Operational Sector") =>
      request<Record<string, unknown>>(
        `/agents/weather/check?latitude=${latitude}&longitude=${longitude}&location_name=${encodeURIComponent(location_name)}`,
        { method: "POST" }
      ),
  },
  routes: {
    recommend: (origin_lat: number, origin_lon: number, dest_lat: number, dest_lon: number) =>
      request<RoutePlan>("/routes/recommend", {
        method: "POST",
        body: JSON.stringify({ origin_lat, origin_lon, dest_lat, dest_lon }),
      }),
    closures: () => request<RoadClosure[]>("/routes/closures"),
    createClosure: (payload: Partial<RoadClosure>) =>
      request<RoadClosure>("/routes/closures", { method: "POST", body: JSON.stringify(payload) }),
    toggleClosure: (id: number) => request<RoadClosure>(`/routes/closures/${id}/toggle`, { method: "PATCH" }),
  },
  simulation: {
    scenarios: () => request<SimulationScenario[]>("/simulation/scenarios"),
    current: () => request<SimulationSession | null>("/simulation/current"),
    sessions: () => request<SimulationSession[]>("/simulation/sessions"),
    start: (scenario_key: "flood" | "earthquake" | "cyclone") =>
      request<SimulationSession>("/simulation/start", {
        method: "POST",
        body: JSON.stringify({ scenario_key }),
      }),
    pause: (id: number) => request<SimulationSession>(`/simulation/${id}/pause`, { method: "POST" }),
    resume: (id: number) => request<SimulationSession>(`/simulation/${id}/resume`, { method: "POST" }),
    step: (id: number) => request<SimulationSession>(`/simulation/${id}/step`, { method: "POST" }),
    reset: (id: number) => request<SimulationSession>(`/simulation/${id}/reset`, { method: "POST" }),
  },
  assistant: {
    chat: (message: string, history: { role: "user" | "assistant"; content: string }[] = []) =>
      request<{
        reply: string;
        used_tools: string[];
        provider: string;
        data_citations: Record<string, unknown>;
      }>("/assistant/chat", { method: "POST", body: JSON.stringify({ message, history }) }),
  },
  analytics: {
    overview: () => request<OverviewKPIs>("/analytics/overview"),
    charts: () => request<AnalyticsChartsData>("/analytics/charts"),
    downloadCsv: () => downloadFile("/analytics/export/csv", "resq_ai_operations_report.csv"),
    downloadPdf: () => downloadFile("/analytics/export/pdf", "resq_ai_operations_report.pdf"),
  },
  notifications: {
    list: () => request<NotificationItem[]>("/notifications"),
    markRead: (id: number) => request<NotificationItem>(`/notifications/${id}/read`, { method: "PATCH" }),
    markAllRead: () => request<{ status: string }>("/notifications/read-all", { method: "POST" }),
  },
  settings: {
    system: () => request<Record<string, unknown>>("/settings/system"),
    auditLogs: () => request<AuditLogItem[]>("/settings/audit-logs"),
  },
};
