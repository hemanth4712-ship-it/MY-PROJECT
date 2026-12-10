export type UserRole = "admin" | "coordinator" | "viewer";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface EmergencyRequest {
  id: number;
  request_code: string;
  title: string;
  disaster_category: string;
  disaster_event_id: number | null;
  location_name: string;
  latitude: number;
  longitude: number;
  affected_people: number;
  food_required: number;
  water_required: number;
  medicine_required: number;
  description: string;
  image_url: string | null;
  status: string;
  priority: "critical" | "high" | "medium" | "low";
  ai_rationale: string;
  is_simulated: boolean;
  created_at: string;
  updated_at: string;
}

export interface Warehouse {
  id: number;
  code: string;
  name: string;
  location_name: string;
  latitude: number;
  longitude: number;
  storage_capacity: number;
  contact_name: string;
  contact_phone: string;
  contact_email: string;
  operational_status: "operational" | "limited" | "offline";
  total_stock: number;
  total_available: number;
  created_at: string;
}

export interface InventoryItem {
  id: number;
  warehouse_id: number;
  warehouse_name: string | null;
  category: string;
  item_name: string;
  unit: string;
  stock_quantity: number;
  reserved_quantity: number;
  available_quantity: number;
  reorder_threshold: number;
  is_low_stock: boolean;
  updated_at: string;
}

export interface InventoryTransaction {
  id: number;
  inventory_item_id: number;
  warehouse_id: number;
  transaction_type: string;
  quantity_delta: number;
  balance_after: number;
  reference_type: string | null;
  reference_id: number | null;
  notes: string;
  created_at: string;
}

export interface Vehicle {
  id: number;
  vehicle_code: string;
  name: string;
  vehicle_type: string;
  capacity_units: number;
  current_location: string;
  latitude: number;
  longitude: number;
  availability_status: "available" | "assigned" | "in_transit" | "maintenance";
  assigned_warehouse_id: number | null;
  current_delivery_id: number | null;
  delivery_status: string;
  created_at: string;
  updated_at: string;
}

export interface VehicleHistory {
  id: number;
  vehicle_id: number;
  delivery_order_id: number | null;
  status: string;
  location_name: string;
  latitude: number;
  longitude: number;
  notes: string;
  recorded_at: string;
}

export interface DeliveryItem {
  id: number;
  inventory_item_id: number;
  category: string;
  quantity_requested: number;
  quantity_allocated: number;
  quantity_delivered: number;
}

export interface RoutePlan {
  waypoints: [number, number][];
  distance_km: number;
  estimated_minutes: number;
  closures_avoided: { id: number; name: string; severity: string; reason: string }[];
  alternative_route_used: boolean;
  provenance: string;
  safety_disclaimer: string;
}

export interface DeliveryOrder {
  id: number;
  order_code: string;
  emergency_request_id: number;
  warehouse_id: number;
  vehicle_id: number | null;
  status: string;
  proposed_by_agent: string;
  approved_by_id: number | null;
  approved_at: string | null;
  route_json: RoutePlan;
  distance_km: number;
  estimated_minutes: number;
  progress_percent: number;
  is_simulated: boolean;
  notes: string;
  created_at: string;
  updated_at: string;
  items: DeliveryItem[];
}

export interface AgentMessage {
  id: number;
  execution_id: number;
  message_uuid: string;
  step_index: number;
  sender_agent: string;
  recipient_agent: string;
  status: string;
  payload_json: Record<string, unknown>;
  rationale: string;
  duration_ms: number;
  created_at: string;
}

export interface AgentExecution {
  id: number;
  execution_uuid: string;
  emergency_request_id: number | null;
  simulation_session_id: number | null;
  trigger_source: string;
  status: string;
  summary: string;
  unified_plan_json: Record<string, unknown>;
  retry_count: number;
  started_at: string;
  completed_at: string | null;
  messages: AgentMessage[];
}

export interface RoadClosure {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  radius_km: number;
  severity: string;
  reason: string;
  is_active: boolean;
  is_simulated: boolean;
  created_at: string;
}

export interface SimulationScenario {
  key: "flood" | "earthquake" | "cyclone";
  name: string;
  category: string;
  severity: string;
  weather: { rainfall_mm_hr: number; wind_kph: number; condition: string; temperature_c: number };
  emergencies_count: number;
  closures_count: number;
}

export interface SimulationSession {
  id: number;
  session_code: string;
  scenario_key: string;
  scenario_name: string;
  disaster_event_id: number | null;
  status: string;
  current_step: number;
  state_json: {
    emergency_ids?: number[];
    execution_ids?: number[];
    delivery_order_ids?: number[];
    closure_ids?: number[];
    logs?: string[];
  };
  report_json: Record<string, unknown>;
  started_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface OverviewKPIs {
  total_emergencies: number;
  critical_emergencies: number;
  pending_approvals: number;
  active_deliveries: number;
  available_warehouses: number;
  total_available_supplies: number;
  available_vehicles: number;
  completed_deliveries: number;
}

export interface AnalyticsChartsData {
  kpis: OverviewKPIs;
  emergency_trends: { category: string; critical: number; high: number; medium: number; low: number; total: number }[];
  supply_distribution: { category: string; key: string; available: number; reserved: number; total: number }[];
  vehicle_utilization: { status: string; count: number }[];
  delivery_performance: { status: string; count: number }[];
  agent_performance: { agent: string; calls: number; avg_ms: number; retries: number }[];
  recent_executions: {
    execution_uuid: string;
    status: string;
    summary: string;
    trigger_source: string;
    started_at: string;
  }[];
  recent_alerts: {
    id: number;
    title: string;
    message: string;
    severity: string;
    category: string;
    created_at: string;
  }[];
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  severity: "info" | "warning" | "critical" | "success";
  category: string;
  is_read: boolean;
  link_path: string | null;
  created_at: string;
}

export interface AuditLogItem {
  id: number;
  actor_email: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details_json: Record<string, unknown>;
  ip_address: string;
  created_at: string;
}
