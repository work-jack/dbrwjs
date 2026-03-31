import { useAuthStore } from '@/stores/authStore'
import type { ApiError } from '@/types/api'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

let refreshPromise: Promise<boolean> | null = null

async function tryRefreshToken(): Promise<boolean> {
  const { refreshToken, setTokens, logout } = useAuthStore.getState()
  if (!refreshToken) {
    logout()
    return false
  }

  try {
    const response = await fetch(`${BASE_URL}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
    })

    if (!response.ok) {
      logout()
      return false
    }

    const result = await response.json()
    setTokens(result.data)
    return true
  } catch {
    logout()
    return false
  }
}

function queueRefresh(): Promise<boolean> {
  if (!refreshPromise) {
    refreshPromise = tryRefreshToken().finally(() => {
      refreshPromise = null
    })
  }
  return refreshPromise
}

class ApiClient {
  private getToken(): string | null {
    return useAuthStore.getState().token
  }

  private async request<T>(
    path: string,
    options: RequestInit = {},
    isRetry = false
  ): Promise<T> {
    const token = this.getToken()

    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (token) {
      ;(headers as Record<string, string>)['Authorization'] = `Bearer ${token}`
    }

    const response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      if (response.status === 401 && !isRetry) {
        const refreshed = await queueRefresh()
        if (refreshed) {
          return this.request<T>(path, options, true)
        }
      }

      if (response.status === 401) {
        useAuthStore.getState().logout()
      }

      if (response.status === 429) {
        const error: ApiError = {
          message: '요청이 너무 많습니다. 잠시 후 다시 시도해주세요.',
          status: 429,
          code: 'RATE_LIMIT_EXCEEDED',
        }
        throw error
      }

      const error: ApiError = {
        message: 'Request failed',
        status: response.status,
      }

      try {
        const body = await response.json()
        error.message = body.message || body.detail || error.message
        error.code = body.code
      } catch {
        // response body is not JSON
      }

      throw error
    }

    if (response.status === 204) {
      return undefined as T
    }

    return response.json()
  }

  get<T>(path: string): Promise<T> {
    return this.request<T>(path)
  }

  post<T>(path: string, body?: unknown): Promise<T> {
    return this.request<T>(path, {
      method: 'POST',
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  put<T>(path: string, body?: unknown): Promise<T> {
    return this.request<T>(path, {
      method: 'PUT',
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  patch<T>(path: string, body?: unknown): Promise<T> {
    return this.request<T>(path, {
      method: 'PATCH',
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  delete<T>(path: string): Promise<T> {
    return this.request<T>(path, { method: 'DELETE' })
  }
}

export const apiClient = new ApiClient()
