import { create } from 'zustand'

const STORAGE_KEY_ADMIN_TOKEN = 'admin_token'
const STORAGE_KEY_ADMIN_USER = 'admin_user'

export interface AdminUser {
  id: string
  email: string
  role: string
}

interface AdminAuthState {
  adminUser: AdminUser | null
  adminToken: string | null
  isAdminAuthenticated: boolean
  adminLogin: (user: AdminUser, token: string) => void
  adminLogout: () => void
}

function loadFromStorage() {
  try {
    const token = localStorage.getItem(STORAGE_KEY_ADMIN_TOKEN)
    const userStr = localStorage.getItem(STORAGE_KEY_ADMIN_USER)
    const user = userStr ? (JSON.parse(userStr) as AdminUser) : null
    return { adminUser: user, adminToken: token }
  } catch {
    return { adminUser: null, adminToken: null }
  }
}

const initial = loadFromStorage()

export const useAdminAuthStore = create<AdminAuthState>((set) => ({
  adminUser: initial.adminUser,
  adminToken: initial.adminToken,
  isAdminAuthenticated: !!initial.adminToken,
  adminLogin: (user, token) => {
    localStorage.setItem(STORAGE_KEY_ADMIN_TOKEN, token)
    localStorage.setItem(STORAGE_KEY_ADMIN_USER, JSON.stringify(user))
    set({
      adminUser: user,
      adminToken: token,
      isAdminAuthenticated: true,
    })
  },
  adminLogout: () => {
    localStorage.removeItem(STORAGE_KEY_ADMIN_TOKEN)
    localStorage.removeItem(STORAGE_KEY_ADMIN_USER)
    set({
      adminUser: null,
      adminToken: null,
      isAdminAuthenticated: false,
    })
  },
}))
