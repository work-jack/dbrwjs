import { apiClient } from './client'
import type { ApiResponse, PaginatedResponse } from '@/types/api'
import type { User, Child } from '@/types/user'
import type { Review } from '@/types/review'
import type { AcademySummary } from '@/types/academy'

export function getMyProfile(): Promise<ApiResponse<User>> {
  return apiClient.get('/users/me')
}

export function updateMyProfile(
  data: Partial<Pick<User, 'nickname'>>
): Promise<ApiResponse<User>> {
  return apiClient.patch('/users/me', data)
}

export function getMyChildren(): Promise<ApiResponse<Child[]>> {
  return apiClient.get('/users/me/children')
}

export function addChild(
  data: Omit<Child, 'id'>
): Promise<ApiResponse<Child>> {
  return apiClient.post('/users/me/children', data)
}

export function updateChild(
  childId: string,
  data: Partial<Omit<Child, 'id'>>
): Promise<ApiResponse<Child>> {
  return apiClient.put(`/users/me/children/${childId}`, data)
}

export function deleteChild(
  childId: string
): Promise<ApiResponse<null>> {
  return apiClient.delete(`/users/me/children/${childId}`)
}

export function getMyReviews(
  page = 1
): Promise<PaginatedResponse<Review>> {
  return apiClient.get(`/users/me/reviews?page=${page}`)
}

export function getMySavedAcademies(
  page = 1
): Promise<PaginatedResponse<AcademySummary>> {
  return apiClient.get(`/users/me/saved-academies?page=${page}`)
}
