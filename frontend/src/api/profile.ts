import api from './client'

export interface ProfileData {
  department: string
  year_of_study: number
  bio?: string
  subjects: string[]
  academic_interests: string[]
  skills: string[]
  career_interests: string[]
  availability: Record<string, any>
}

export interface ProfileResponse extends ProfileData {
  id: string
  user_id: string
  name: string
  email: string
  profile_picture_url?: string
  created_at: string
  updated_at: string
}

export const profileApi = {
  getDepartments: () =>
    api.get<string[]>('/api/v1/profile/departments'),

  getMyProfile: () =>
    api.get<ProfileResponse>('/api/v1/profile/me'),

  getUserProfile: (userId: string) =>
    api.get<ProfileResponse>(`/api/v1/profile/${userId}`),

  createProfile: (data: ProfileData) =>
    api.post<ProfileResponse>('/api/v1/profile', data),

  updateProfile: (data: Partial<ProfileData>) =>
    api.put<ProfileResponse>('/api/v1/profile/me', data),

  uploadPicture: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<{ profile_picture_url: string; message: string }>(
      '/api/v1/profile/picture',
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    )
  },
}
