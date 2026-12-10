import api from './client'

export interface ParticipantData {
  user_id: string
  name: string
  email: string
  avatar_url?: string
  last_read_at: string
}

export interface MessageData {
  id: string
  conversation_id: string
  sender_id: string
  sender_name: string
  sender_avatar?: string
  content: string
  attachments: string[]
  read_at?: string
  is_mine: boolean
  created_at: string
}

export interface ConversationData {
  id: string
  type: 'direct' | 'group'
  name?: string
  participants: ParticipantData[]
  unread_count: number
  last_message?: MessageData
  created_at: string
  updated_at: string
}

export const chatApi = {
  getOrCreateConversation: (data: { participant_user_id?: string; participant_ids?: string[]; name?: string }) =>
    api.post<ConversationData>('/api/v1/chat/conversations', data),

  listMyConversations: () =>
    api.get<ConversationData[]>('/api/v1/chat/conversations'),

  getMessages: (conversationId: string, limit: number = 50) =>
    api.get<MessageData[]>(`/api/v1/chat/conversations/${conversationId}/messages`, { params: { limit } }),

  sendMessageRest: (conversationId: string, content: string, attachments: string[] = []) =>
    api.post<MessageData>(`/api/v1/chat/conversations/${conversationId}/messages`, { content, attachments }),

  markRead: (conversationId: string) =>
    api.post<{ message: string }>(`/api/v1/chat/conversations/${conversationId}/read`),

  uploadAttachment: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<{ file_url: string }>('/api/v1/chat/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}
