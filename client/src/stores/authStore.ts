import { create } from 'zustand'
import type { User, AuthTokens } from '@/types/user'

const STORAGE_KEY_TOKEN = 'auth_token'
const STORAGE_KEY_REFRESH = 'auth_refresh_token'
const STORAGE_KEY_USER = 'auth_user'

function loadFromStorage(): {
  user: User | null
  token: string | null
  refreshToken: string | null
} {
  try {
    const token = localStorage.getItem(STORAGE_KEY_TOKEN)
    const refreshToken = localStorage.getItem(STORAGE_KEY_REFRESH)
    const userStr = localStorage.getItem(STORAGE_KEY_USER)
    const user = userStr ? (JSON.parse(userStr) as User) : null
    return { user, token, refreshToken }
  } catch {
    return { user: null, token: null, refreshToken: null }
  }
}

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  login: (user: User, tokens: AuthTokens) => void
  logout: () => void
  setUser: (user: User) => void
  setTokens: (tokens: AuthTokens) => void
}

const initial = loadFromStorage()

export const useAuthStore = create<AuthState>((set) => ({
  user: initial.user,
  token: initial.token,
  refreshToken: initial.refreshToken,
  isAuthenticated: !!initial.token,
  login: (user, tokens) => {
    localStorage.setItem(STORAGE_KEY_TOKEN, tokens.access_token)
    localStorage.setItem(STORAGE_KEY_REFRESH, tokens.refresh_token)
    localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(user))
    set({
      user,
      token: tokens.access_token,
      refreshToken: tokens.refresh_token,
      isAuthenticated: true,
    })
  },
  logout: () => {
    localStorage.removeItem(STORAGE_KEY_TOKEN)
    localStorage.removeItem(STORAGE_KEY_REFRESH)
    localStorage.removeItem(STORAGE_KEY_USER)
    set({
      user: null,
      token: null,
      refreshToken: null,
      isAuthenticated: false,
    })
  },
  setUser: (user) => {
    localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(user))
    set({ user })
  },
  setTokens: (tokens) => {
    localStorage.setItem(STORAGE_KEY_TOKEN, tokens.access_token)
    localStorage.setItem(STORAGE_KEY_REFRESH, tokens.refresh_token)
    set({
      token: tokens.access_token,
      refreshToken: tokens.refresh_token,
    })
  },
}))
