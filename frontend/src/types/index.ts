/** TypeScript type definitions for the threat intelligence platform. */

export interface User {
  id: string
  username: string
  email: string
  role: string | null
  role_name: string | null
  is_active: boolean
  theme_preference: 'light' | 'dark' | 'system'
  avatar: string
  date_joined: string
  last_login: string | null
}

export interface Role {
  id: string
  name: string
  description: string
  permissions: string[]
  is_system: boolean
  created_at: string
}

export interface ThreatIntel {
  id: string
  title: string
  description: string
  threat_type: string
  severity: 'critical' | 'high' | 'medium' | 'low'
  source: string
  source_url: string
  status: 'new' | 'investigation' | 'confirmed' | 'false_positive' | 'closed'
  affected_systems: string[]
  tags: Tag[]
  iocs: IOC[]
  created_by_name: string | null
  created_at: string
  updated_at: string
}

export interface ThreatIntelListItem {
  id: string
  title: string
  threat_type: string
  severity: string
  source: string
  status: string
  tags: Tag[]
  created_by_name: string | null
  ioc_count: number
  created_at: string
  updated_at: string
}

export interface IOC {
  id: string
  ioc_type: string
  value: string
  description: string
  confidence: number
  first_seen: string
  last_seen: string
  is_active: boolean
}

export interface Tag {
  id: string
  name: string
  color: string
  created_at: string
}

export interface Alert {
  id: string
  title: string
  severity: string
  status: 'pending' | 'processing' | 'resolved' | 'dismissed'
  rule_name: string | null
  intel_title: string | null
  assigned_to: string | null
  created_at: string
  updated_at: string
}

export interface AlertDetail extends Alert {
  description: string
  related_intel: string | null
  resolution_notes: string
  resolved_at: string | null
}

export interface AlertRule {
  id: string
  name: string
  description: string
  conditions: AlertCondition[]
  enabled: boolean
  notify_roles: string[]
  created_at: string
}

export interface AlertCondition {
  field: string
  operator: 'eq' | 'ne' | 'in'
  value: string | string[]
}

export interface Notification {
  id: string
  title: string
  content: string
  is_read: boolean
  notification_type: string
  alert: string | null
  created_at: string
}

export interface ImportTask {
  id: string
  file: string
  file_type: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  total_rows: number
  success_rows: number
  failed_rows: number
  error_log: string
  created_by_name: string | null
  created_at: string
  completed_at: string | null
}

export interface AuditLog {
  id: string
  username: string | null
  action: string
  module: string
  object_id: string
  object_repr: string
  detail: Record<string, unknown>
  ip_address: string | null
  created_at: string
}

export interface ApiResponse<T> {
  success: boolean
  data: T
  message: string | null
  meta?: {
    page: number
    page_size: number
    total: number
  }
}

export interface DashboardSummary {
  today_threats: number
  active_alerts: number
  pending_intel: number
  total_threats: number
}

export interface SeverityItem {
  severity: string
  count: number
}

export interface TrendItem {
  date: string
  count: number
}
