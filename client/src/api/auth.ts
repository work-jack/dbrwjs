import { apiClient } from './client'
import type { ApiResponse } from '@/types/api'
import type { AuthTokens, User } from '@/types/user'

interface LoginResponse {
  user: User
  tokens: AuthTokens
}

export function loginWithKakao(
  code: string,
  redirectUri: string
): Promise<ApiResponse<LoginResponse>> {
  return apiClient.post('/auth/kakao', { code, redirect_uri: redirectUri })
}

export function loginWithNaver(
  code: string,
  state: string,
  redirectUri: string
): Promise<ApiResponse<LoginResponse>> {
  return apiClient.post('/auth/naver', {
    code,
    state,
    redirect_uri: redirectUri,
  })
}

export function refreshToken(
  refreshToken: string
): Promise<ApiResponse<AuthTokens>> {
  return apiClient.post('/auth/refresh', { refresh_token: refreshToken })
}

export function logout(): Promise<ApiResponse<null>> {
  return apiClient.post('/auth/logout')
}

export function withdraw(): Promise<ApiResponse<null>> {
  return apiClient.delete('/auth/withdraw')
}
