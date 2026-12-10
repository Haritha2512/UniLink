import api from './client'

export interface RegisterData { name: string; email: string; password: string }
export interface LoginData    { email: string; password: string }
export interface VerifyOTPData{ email: string; otp: string }

export const authApi = {
  register: (data: RegisterData) =>
    api.post<{ message: string }>('/api/v1/auth/register', data),

  verifyOTP: (data: VerifyOTPData) =>
    api.post<{ user: UserResponse; tokens: TokenResponse }>('/api/v1/auth/verify-otp', data),

  login: (data: LoginData) =>
    api.post<{ user: UserResponse; tokens: TokenResponse }>('/api/v1/auth/login', data),

  refresh: (refresh_token: string) =>
    api.post<TokenResponse>('/api/v1/auth/refresh', { refresh_token }),

  logout: (refreshToken?: string) =>
    api.post('/api/v1/auth/logout', {}, {
      headers: refreshToken ? { 'X-Refresh-Token': refreshToken } : {},
    }),

  me: () => api.get<UserResponse>('/api/v1/auth/me'),
}

export interface UserResponse {
  id: string
  name: string
  email: string
  is_verified: boolean
  created_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}
