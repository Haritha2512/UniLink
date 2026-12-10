import api from './client'

export interface GroupData {
  id: string
  name: string
  description: string
  department: string
  subject: string
  admin_id: string
  admin_name: string
  member_count: number
  is_member: boolean
  is_admin: boolean
  created_at: string
  updated_at: string
}

export interface GroupSearchResponse {
  items: GroupData[]
  total: number
  page: number
  pages: number
}

export interface PostData {
  id: string
  group_id: string
  author_id: string
  author_name: string
  author_avatar?: string
  content: string
  attachments: string[]
  reactions: Record<string, string[]>
  reaction_counts: Record<string, number>
  user_reacted_emoji?: string
  created_at: string
}

export interface ResourceData {
  id: string
  group_id: string
  uploader_id: string
  uploader_name: string
  title: string
  description?: string
  file_url: string
  file_type: string
  file_size: number
  created_at: string
}

export interface GroupMemberData {
  user_id: string
  name: string
  email: string
  avatar_url?: string
  role: 'admin' | 'member'
  joined_at: string
}

export interface GroupSearchParams {
  department?: string
  subject?: string
  query?: string
  page?: number
  limit?: number
}

export const groupsApi = {
  createGroup: (data: { name: string; description: string; department: string; subject: string }) =>
    api.post<GroupData>('/api/v1/groups/create', data),

  discoverGroups: (params: GroupSearchParams) =>
    api.get<GroupSearchResponse>('/api/v1/groups/discover', { params }),

  getMyGroups: () =>
    api.get<GroupData[]>('/api/v1/groups/my'),

  getGroupDetail: (id: string) =>
    api.get<GroupData>(`/api/v1/groups/${id}`),

  joinGroup: (id: string) =>
    api.post<GroupData>(`/api/v1/groups/${id}/join`),

  leaveGroup: (id: string) =>
    api.post<{ message: string }>(`/api/v1/groups/${id}/leave`),

  // Discussion Feed
  getGroupPosts: (groupId: string) =>
    api.get<PostData[]>(`/api/v1/groups/${groupId}/posts`),

  createPost: (groupId: string, data: { content: string; attachments?: string[] }) =>
    api.post<PostData>(`/api/v1/groups/${groupId}/posts`, data),

  reactToPost: (groupId: string, postId: string, emoji: string) =>
    api.post<PostData>(`/api/v1/groups/${groupId}/posts/${postId}/react`, { emoji }),

  // Resources & Notes
  getGroupResources: (groupId: string) =>
    api.get<ResourceData[]>(`/api/v1/groups/${groupId}/resources`),

  uploadResource: (groupId: string, file: File, title: string, description?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('title', title)
    if (description) formData.append('description', description)
    return api.post<ResourceData>(`/api/v1/groups/${groupId}/resources`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  getGroupMembers: (groupId: string) =>
    api.get<GroupMemberData[]>(`/api/v1/groups/${groupId}/members`),
}
