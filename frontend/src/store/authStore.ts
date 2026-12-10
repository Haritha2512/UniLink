import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { UserResponse } from '@/api/auth'

interface AuthState {
  user: UserResponse | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  pendingEmail: string | null  // email awaiting OTP verification

  setUser: (user: UserResponse) => void
  setTokens: (access: string, refresh: string) => void
  setPendingEmail: (email: string | null) => void
  setAuth: (user: UserResponse, access: string, refresh: string) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,
      pendingEmail: null,

      setUser: (user) => set({ user }),

      setTokens: (accessToken, refreshToken) => set({ accessToken, refreshToken }),

      setPendingEmail: (pendingEmail) => set({ pendingEmail }),

      setAuth: (user, accessToken, refreshToken) =>
        set({ user, accessToken, refreshToken, isAuthenticated: true, pendingEmail: null }),

      logout: () =>
        set({
          user: null,
          accessToken: null,
          refreshToken: null,
          isAuthenticated: false,
          pendingEmail: null,
        }),
    }),
    {
      name: 'unilink-auth',
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        isAuthenticated: state.isAuthenticated,
        pendingEmail: state.pendingEmail,
      }),
    }
  )
)
