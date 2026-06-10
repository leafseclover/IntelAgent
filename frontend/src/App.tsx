/** Root application component with routing and theme provider. */
import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { ConfigProvider, App as AntApp } from 'antd'
import { useThemeStore } from '@/stores/themeStore'
import { getThemeConfig } from '@/theme'
import { AppLayout } from '@/components/layout/AppLayout'
import { LoginPage } from '@/pages/login/LoginPage'
import { DashboardPage } from '@/pages/dashboard/DashboardPage'
import { ThreatListPage } from '@/pages/threats/ThreatListPage'
import { ThreatDetailPage } from '@/pages/threats/ThreatDetailPage'
import { AlertListPage } from '@/pages/alerts/AlertListPage'
import { AlertRulePage } from '@/pages/alerts/AlertRulePage'
import { ImportPage } from '@/pages/collector/ImportPage'
import { UserListPage } from '@/pages/users/UserListPage'
import { AuditLogPage } from '@/pages/users/AuditLogPage'
import { useAuthStore } from '@/stores/authStore'

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

const App: React.FC = () => {
  const mode = useThemeStore((s) => s.mode)
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)

  return (
    <ConfigProvider theme={getThemeConfig(mode)}>
      <AntApp>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={
              isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />
            } />
            <Route path="/" element={
              <ProtectedRoute>
                <AppLayout />
              </ProtectedRoute>
            }>
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<DashboardPage />} />
              <Route path="threats" element={<ThreatListPage />} />
              <Route path="threats/new" element={<ThreatDetailPage />} />
              <Route path="threats/:id" element={<ThreatDetailPage />} />
              <Route path="threats/:id/edit" element={<ThreatDetailPage />} />
              <Route path="alerts" element={<AlertListPage />} />
              <Route path="alert-rules" element={<AlertRulePage />} />
              <Route path="collector" element={<ImportPage />} />
              <Route path="users" element={<UserListPage />} />
              <Route path="audit-logs" element={<AuditLogPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </AntApp>
      </BrowserRouter>
    </ConfigProvider>
  )
}

export default App
