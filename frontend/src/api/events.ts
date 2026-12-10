import api from './client'

export interface EventData {
  id: string
  title: string
  description: string
  event_type: 'hackathon' | 'seminar' | 'workshop' | 'cultural' | 'sports' | 'other'
  event_date: string
  venue: string
  organizer: string
  organizer_id: string
  registration_link?: string
  banner_url?: string
  max_participants?: number
  registration_count: number
  is_registered: boolean
  is_organizer: boolean
  created_at: string
  updated_at: string
}

export interface EventSearchResponse {
  items: EventData[]
  total: number
  page: number
  pages: number
}

export interface EventRegistrationItem {
  id: string
  event_id: string
  user_id: string
  registered_at: string
  event: EventData
}

export interface EventSearchParams {
  event_type?: string
  upcoming_only?: boolean
  query?: string
  page?: number
  limit?: number
}

export const eventsApi = {
  createEvent: (formData: FormData) =>
    api.post<EventData>('/api/v1/events/create', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  listEvents: (params: EventSearchParams) =>
    api.get<EventSearchResponse>('/api/v1/events/list', { params }),

  getEventDetail: (id: string) =>
    api.get<EventData>(`/api/v1/events/${id}`),

  registerForEvent: (id: string) =>
    api.post<EventData>(`/api/v1/events/${id}/register`),

  cancelRegistration: (id: string) =>
    api.delete<{ message: string }>(`/api/v1/events/${id}/register`),

  getMyRegistrations: () =>
    api.get<EventRegistrationItem[]>('/api/v1/events/my-registrations'),
}
