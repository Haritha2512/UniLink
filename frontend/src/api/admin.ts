import api from './client'

export interface AnalyticsData {
  total_users: number
  total_study_groups: number
  total_events: number
  active_listings: number
  pending_reports: number
  total_connections: number
}

export interface AdminUserData {
  id: string
  name: string
  email: string
  role: string
  is_active: boolean
  is_verified: boolean
  department?: string
  created_at: string
}

export interface ModerationReportData {
  id: string
  reporter_id: string
  reporter_name: string
  content_type: string
  content_id: string
  reason: string
  status: string
  created_at: string
}

export interface AuditLogData {
  id: string
  admin_id: string
  admin_name: string
  action: string
  target_type: string
  target_id: string
  details?: string
  created_at: string
}

export const adminApi = {
  createReport: (contentType: string, contentId: string, reason: string) =>
    api.post<ModerationReportData>('/api/v1/admin/reports', { content_type: contentType, content_id: contentId, reason }),

  getAnalytics: () =>
    api.get<AnalyticsData>('/api/v1/admin/analytics'),

  listUsers: (limit: number = 100) =>
    api.get<AdminUserData[]>('/api/v1/admin/users', { params: { limit } }),

  banUser: (userId: string, reason?: string) =>
    api.post<{ message: string }>(`/api/v1/admin/users/${userId}/ban`, null, { params: { reason } }),

  unbanUser: (userId: string) =>
    api.post<{ message: string }>(`/api/v1/admin/users/${userId}/unban`),

  removeContent: (contentType: string, contentId: string) =>
    api.delete<{ message: string }>(`/api/v1/admin/content/${contentType}/${contentId}`),

  listReports: (statusFilter?: string) =>
    api.get<ModerationReportData[]>('/api/v1/admin/reports', { params: { status_filter: statusFilter } }),

  resolveReport: (reportId: string, action: 'action_taken' | 'dismissed') =>
    api.put<{ message: string }>(`/api/v1/admin/reports/${reportId}/resolve`, null, { params: { action } }),

  listAuditLogs: (limit: number = 50) =>
    api.get<AuditLogData[]>('/api/v1/admin/audit-logs', { params: { limit } }),
}
