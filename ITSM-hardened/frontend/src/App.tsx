import { Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { Sidebar } from '@/components/layout/Sidebar';
import { Topbar } from '@/components/layout/Topbar';
import { ProtectedRoute } from '@/components/layout/ProtectedRoute';
import { CommandPalette } from '@/components/ui/CommandPalette';
import { useUIStore } from '@/stores/uiStore';
import { useAuthStore } from '@/stores/authStore';
import { cn } from '@/lib/utils';
import { useEffect } from 'react';

// Lazy load pages for better performance
import DirectionsPage from '@/pages/DirectionsPage';
import { usePreferencesStore } from '@/stores/preferencesStore';
import { WidgetPicker } from '@/components/common/WidgetPicker';
import LoginPage from '@/pages/LoginPage';
import RegisterPage from '@/pages/RegisterPage';
import ForgotPasswordPage from '@/pages/ForgotPasswordPage';
import ResetPasswordPage from '@/pages/ResetPasswordPage';
import DashboardPage from '@/pages/DashboardPage';
import ActifsListPage from '@/pages/ActifsListPage';
import ActifFormPage from '@/pages/ActifFormPage';
import UnauthorizedPage from '@/pages/UnauthorizedPage';
import AttributionsPage from '@/pages/AttributionsPage';
import LicencesPage from '@/pages/LicencesPage';
import UsersPage from '@/pages/UsersPage';
import AuditLogsPage from '@/pages/AuditLogsPage';
import SettingsPage from '@/pages/SettingsPage';
import EquipementAgePage from '@/pages/EquipementAgePage';
import StockSituationPage from '@/pages/StockSituationPage';
import ImprimantesPage from '@/pages/ImprimantesPage';
import ReformePage from '@/pages/ReformePage';
import ArchivePage from '@/pages/ArchivePage';
import PVGarantiePage from '@/pages/PVGarantiePage';

const MainLayout = () => {
  const { user } = useAuthStore();
  useEffect(() => {
    usePreferencesStore.getState().load(user?.id ?? null);
  }, [user?.id]);
  const { sidebarCollapsed } = useUIStore();
  const { isSessionExpired, clearAuth } = useAuthStore();

  // Check session expiration periodically
  useEffect(() => {
    const checkSession = () => {
      if (isSessionExpired()) {
        clearAuth();
        window.location.href = '/login';
      }
    };

    // Check every minute
    const interval = setInterval(checkSession, 60000);
    
    return () => clearInterval(interval);
  }, [isSessionExpired, clearAuth]);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 dark:text-gray-100">
      <Sidebar />
      <div
        className={cn(
          "transition-all duration-300 min-h-screen flex flex-col",
          "lg:pl-[264px]",
          sidebarCollapsed ? "lg:pl-[76px]" : ""
        )}
      >
        <Topbar />
        <main className="flex-1 p-4 lg:p-6 overflow-auto">
          <Outlet />
        </main>
        <footer className="p-4 text-center text-xs text-gray-500 border-t border-gray-200 dark:border-gray-800 dark:text-gray-400">
          &copy; {new Date().getFullYear()} Ministère du Tourisme - SIGAI v1.0.0
        </footer>
      </div>
      <CommandPalette />
      <WidgetPicker />
    </div>
  );
};


function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/unauthorized" element={<UnauthorizedPage />} />

      {/* Protected Layout Routes */}
      <Route element={
        <ProtectedRoute>
          <MainLayout />
        </ProtectedRoute>
      }>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/actifs" element={<ActifsListPage />} />
        <Route path="/actifs/new" element={<ActifFormPage />} />
        <Route path="/actifs/:id/edit" element={<ActifFormPage />} />
        <Route path="/attributions" element={<AttributionsPage />} />
        <Route path="/licences" element={<LicencesPage />} />
        <Route path="/users" element={<UsersPage />} />
        <Route path="/audit-logs" element={<AuditLogsPage />} />
        <Route path="/directions" element={<DirectionsPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/stock-situation" element={<StockSituationPage />} />
        <Route path="/equipement-age" element={<EquipementAgePage />} />
        <Route path="/imprimantes" element={<ImprimantesPage />} />
        <Route path="/garanties-pv" element={<PVGarantiePage />} />
        <Route path="/reformes" element={<ReformePage />} />
        <Route path="/archives" element={<ArchivePage />} />
        
        {/* Default route inside layout */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
      </Route>

      {/* 404 Redirect */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

export default App;
