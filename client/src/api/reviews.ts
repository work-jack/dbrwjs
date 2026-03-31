import { apiClient } from './client'
import type { ApiResponse, PaginatedResponse } from '@/types/api'
import type { Review, ReviewCreateData, ReviewUpdateData, ReviewComment } from '@/types/review'

export function getAcademyReviews(
  academyId: string,
  page = 1,
  sort = 'latest',
  size?: number
): Promise<PaginatedResponse<Review>> {
  const params = new URLSearchParams({ page: String(page), sort })
  if (size != null) params.set('size', String(size))
  return apiClient.get(`/academies/${academyId}/reviews?${params.toString()}`)
}

export function getRecentReviews(): Promise<ApiResponse<Review[]>> {
  return apiClient.get('/reviews/recent')
}

export function createReview(
  academyId: string,
  data: ReviewCreateData
): Promise<ApiResponse<Review>> {
  return apiClient.post(`/academies/${academyId}/reviews`, data)
}

export function updateReview(
  reviewId: string,
  data: ReviewUpdateData
): Promise<ApiResponse<Review>> {
  return apiClient.put(`/reviews/${reviewId}`, data)
}

export function deleteReview(
  reviewId: string
): Promise<ApiResponse<null>> {
  return apiClient.delete(`/reviews/${reviewId}`)
}

export function reportReview(
  reviewId: string,
  reason: string
): Promise<ApiResponse<null>> {
  return apiClient.post(`/reviews/${reviewId}/report`, { reason })
}

// 리뷰 댓글 API
export function getReviewComments(
  reviewId: string
): Promise<ApiResponse<ReviewComment[]>> {
  return apiClient.get(`/reviews/${reviewId}/comments`)
}

export function addReviewComment(
  reviewId: string,
  content: string
): Promise<ApiResponse<ReviewComment>> {
  return apiClient.post(`/reviews/${reviewId}/comments`, { content })
}

export function deleteReviewComment(
  commentId: string
): Promise<ApiResponse<null>> {
  return apiClient.delete(`/comments/${commentId}`)
}
