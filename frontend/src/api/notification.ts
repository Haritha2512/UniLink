import api from './client'

export interface NotificationData {
  id: string
  user_id: string
  type: string
  title: string
  body: string
  data: Record<string, any>
  is_read: boolean
  created_at: string
}

export const notificationApi = {
  registerDeviceToken: (fcmToken: string) =>
    api.post<{ message: string }>('/api/v1/notifications/device-token', { fcm_token: fcmToken }),

  listMyNotifications: (limit: number = 50) =>
    api.get<NotificationData[]>('/api/v1/notifications/my', { params: { limit } }),

  markRead: (id: string) =>
    api.put<{ message: string }>(`/api/v1/notifications/${id}/read`),

  markAllRead: () =>
    api.put<{ message: string }>('/api/v1/notifications/read-all'),

  getUnreadCount: () =>
    api.get<{ unread_count: number }>('/api/v1/notifications/unread-count'),
}
