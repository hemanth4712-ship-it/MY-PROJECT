import type { ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { LoadingState } from "./components/common/UI";
import { AppShell } from "./components/layout/AppShell";
import { AuthProvider, useAuth } from "./context/AuthContext";
import AgentNetworkPage from "./pages/AgentNetworkPage";
import AnalyticsPage from "./pages/AnalyticsPage";
import EmergenciesPage from "./pages/EmergenciesPage";
import EmergencyDetailPage from "./pages/EmergencyDetailPage";
import FleetPage from "./pages/FleetPage";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import NotificationsPage from "./pages/NotificationsPage";
import OverviewPage from "./pages/OverviewPage";
import ResourcesPage from "./pages/ResourcesPage";
import RouteIntelligencePage from "./pages/RouteIntelligencePage";
import SettingsPage from "./pages/SettingsPage";
import SimulationPage from "./pages/SimulationPage";
import WarehousesPage from "./pages/WarehousesPage";

function ProtectedRoute({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <LoadingState message="Verifying command session..." />;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/app"
            element={
              <ProtectedRoute>
                <AppShell />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/app/overview" replace />} />
            <Route path="overview" element={<OverviewPage />} />
            <Route path="emergencies" element={<EmergenciesPage />} />
            <Route path="emergencies/:id" element={<EmergencyDetailPage />} />
            <Route path="agents" element={<AgentNetworkPage />} />
            <Route path="resources" element={<ResourcesPage />} />
            <Route path="warehouses" element={<WarehousesPage />} />
            <Route path="fleet" element={<FleetPage />} />
            <Route path="routes" element={<RouteIntelligencePage />} />
            <Route path="simulation" element={<SimulationPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
            <Route path="notifications" element={<NotificationsPage />} />
            <Route path="settings" element={<SettingsPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
