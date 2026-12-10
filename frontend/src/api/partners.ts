import api from './client'
import { ProfileResponse } from './profile'

export interface PartnerCardData extends ProfileResponse {
  match_percentage: number
  overlapping_skills: string[]
  overlapping_subjects: string[]
  connection_status: 'none' | 'pending_sent' | 'pending_received' | 'accepted' | 'rejected'
  connection_id?: string
}

export interface PartnerSearchResponse {
  items: PartnerCardData[]
  total: number
  page: number
  pages: number
}

export interface ConnectionItem {
  id: string
  status: 'pending' | 'accepted' | 'rejected'
  created_at: string
  other_user: PartnerCardData
}

export interface PendingConnectionsResponse {
  incoming: ConnectionItem[]
  outgoing: ConnectionItem[]
}

export interface PartnerSearchParams {
  department?: string
  year_of_study?: number
  subject?: string
  skill?: string
  query?: string
  page?: number
  limit?: number
}

export const partnersApi = {
  searchPartners: (params: PartnerSearchParams) =>
    api.get<PartnerSearchResponse>('/api/v1/partners/search', { params }),

  getTopRecommendations: (limit = 6) =>
    api.get<PartnerSearchResponse>('/api/v1/partners/recommendations', { params: { limit } }),

  sendConnectionRequest: (receiverId: string) =>
    api.post<{ message: string; connection_id: string; status: string }>('/api/v1/connections/request', {
      receiver_id: receiverId,
    }),

  respondToRequest: (connectionId: string, status: 'accepted' | 'rejected') =>
    api.put<{ message: string; connection_id: string; status: string }>(`/api/v1/connections/${connectionId}/respond`, {
      status,
    }),

  getMyConnections: () =>
    api.get<ConnectionItem[]>('/api/v1/connections/my'),

  getPendingRequests: () =>
    api.get<PendingConnectionsResponse>('/api/v1/connections/pending'),
}
