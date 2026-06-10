/** Axios API client with JWT interceptor. */
import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/authStore'
import type { ApiResponse } from '@/types'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor: attach JWT token
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().token
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor: handle 401 & auto-refresh
let isRefreshing = false
let pendingQueue: Array<{ resolve: (token: string) => void; reject: (err: unknown) => void }> = []

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiResponse<unknown>>) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingQueue.push({
            resolve: (token: string) => {
              originalRequest.headers.Authorization = `Bearer ${token}`
              resolve(api(originalRequest))
            },
            reject,
          })
        })
      }

      originalRequest._retry = true
      isRefreshing = true

      const refreshToken = useAuthStore.getState().refreshToken
      if (!refreshToken) {
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(error)
      }

      try {
        const res = await axios.post('/api/v1/auth/refresh/', {
          refresh: refreshToken,
        })
        const newToken = res.data.access
        useAuthStore.setState({ token: newToken })

        pendingQueue.forEach((p) => p.resolve(newToken))
        pendingQueue = []

        originalRequest.headers.Authorization = `Bearer ${newToken}`
        return api(originalRequest)
      } catch {
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(error)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

export default api

// ─── Auth API ──────────────────────────────────────────────────────
export const authApi = {
  login: (username: string, password: string) =>
    api.post('/auth/login/', { username, password }),
  logout: (refreshToken?: string) =>
    api.post('/auth/logout/', { refresh_token: refreshToken }),
  me: () => api.get('/auth/me/'),
  changePassword: (oldPassword: string, newPassword: string) =>
    api.post('/auth/password/', { old_password: oldPassword, new_password: newPassword }),
}

// ─── Users API ─────────────────────────────────────────────────────
export const usersApi = {
  list: (params?: Record<string, unknown>) => api.get('/users/', { params }),
  detail: (id: string) => api.get(`/users/${id}/`),
  create: (data: Record<string, unknown>) => api.post('/users/', data),
  update: (id: string, data: Record<string, unknown>) =>
    api.put(`/users/${id}/`, data),
  delete: (id: string) => api.delete(`/users/${id}/`),
}

// ─── Roles API ─────────────────────────────────────────────────────
export const rolesApi = {
  list: () => api.get('/roles/'),
  create: (data: Record<string, unknown>) => api.post('/roles/', data),
  update: (id: string, data: Record<string, unknown>) =>
    api.put(`/roles/${id}/`, data),
  delete: (id: string) => api.delete(`/roles/${id}/`),
}

// ─── Threats API ───────────────────────────────────────────────────
export const threatsApi = {
  list: (params?: Record<string, unknown>) =>
    api.get('/threats/', { params }),
  detail: (id: string) => api.get(`/threats/${id}/`),
  create: (data: Record<string, unknown>) => api.post('/threats/', data),
  update: (id: string, data: Record<string, unknown>) =>
    api.put(`/threats/${id}/`, data),
  delete: (id: string) => api.delete(`/threats/${id}/`),
  batchDelete: (ids: string[]) =>
    api.post('/threats/batch_delete/', { ids }),
  batchTag: (ids: string[], tagIds: string[]) =>
    api.post('/threats/batch_tag/', { ids, tag_ids: tagIds }),
  export: (params?: Record<string, unknown>) =>
    api.get('/threats/export/', { params }),
  relations: (id: string) => api.get(`/threats/${id}/relations/`),
}

// ─── Tags API ──────────────────────────────────────────────────────
export const tagsApi = {
  list: () => api.get('/tags/'),
  create: (data: Record<string, unknown>) => api.post('/tags/', data),
  delete: (id: string) => api.delete(`/tags/${id}/`),
}

// ─── Dashboard API ─────────────────────────────────────────────────
export const dashboardApi = {
  summary: () => api.get('/dashboard/summary/'),
  severityDistribution: () => api.get('/dashboard/severity-distribution/'),
  typeDistribution: () => api.get('/dashboard/type-distribution/'),
  trend: (days = 30) => api.get(`/dashboard/trend/?days=${days}`),
  recentThreats: () => api.get('/dashboard/recent-threats/'),
  recentAlerts: () => api.get('/dashboard/recent-alerts/'),
  sourceDistribution: () => api.get('/dashboard/source-distribution/'),
}

// ─── Alerts API ────────────────────────────────────────────────────
export const alertsApi = {
  list: (params?: Record<string, unknown>) => api.get('/alerts/', { params }),
  detail: (id: string) => api.get(`/alerts/${id}/`),
  update: (id: string, data: Record<string, unknown>) =>
    api.patch(`/alerts/${id}/`, data),
}

export const alertRulesApi = {
  list: () => api.get('/alert-rules/'),
  create: (data: Record<string, unknown>) => api.post('/alert-rules/', data),
  update: (id: string, data: Record<string, unknown>) =>
    api.put(`/alert-rules/${id}/`, data),
  delete: (id: string) => api.delete(`/alert-rules/${id}/`),
}

// ─── Notifications API ─────────────────────────────────────────────
export const notificationsApi = {
  list: () => api.get('/notifications/'),
  unreadCount: () => api.get('/notifications/unread_count/'),
  read: (id: string) => api.patch(`/notifications/${id}/read/`),
  readAll: () => api.post('/notifications/read_all/'),
}

// ─── Collector API ─────────────────────────────────────────────────
export const collectorApi = {
  import: (formData: FormData) =>
    api.post('/collector/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  importTasks: (params?: Record<string, unknown>) =>
    api.get('/collector/import-tasks/', { params }),
  importTaskDetail: (id: string) =>
    api.get(`/collector/import-tasks/${id}/`),
  downloadTemplate: (fileType: string) =>
    api.get(`/collector/templates/${fileType}/`),
}

// ─── Audit Logs API ────────────────────────────────────────────────
export const auditLogsApi = {
  list: (params?: Record<string, unknown>) =>
    api.get('/audit-logs/', { params }),
}
