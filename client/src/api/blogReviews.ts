import { apiClient } from './client'
import type { ApiResponse } from '@/types/api'
import type { BlogReview } from '@/types/blogReview'

interface BlogReviewListData {
  items: BlogReview[]
}

export function getBlogReviews(
  academyId: string
): Promise<ApiResponse<BlogReviewListData>> {
  return apiClient.get(`/academies/${academyId}/blog-reviews`)
}

export function submitBlogReview(
  academyId: string,
  blogUrl: string
): Promise<ApiResponse<BlogReview>> {
  return apiClient.post(`/academies/${academyId}/blog-reviews`, {
    blog_url: blogUrl,
  })
}
