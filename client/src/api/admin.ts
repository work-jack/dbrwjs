import { useAdminAuthStore } from '@/stores/adminAuthStore'
import type { ApiResponse, PaginatedResponse, ApiError } from '@/types/api'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

async function adminRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = useAdminAuthStore.getState().adminToken

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers,
  })

  if (!response.ok) {
    if (response.status === 401) {
      useAdminAuthStore.getState().adminLogout()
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

// --- Types ---

export interface DashboardData {
  total_academies: number
  total_reviews: number
  total_users: number
  pending_requests: number
  reported_reviews: number
  recent_stats: {
    new_academies_7d: number
    new_reviews_7d: number
    new_users_7d: number
  }
}

export interface AdminAcademyItem {
  id: string
  name: string
  categories: { slug: string; name: string }[]
  status: string
  address: string
  phone: string | null
  rating_avg: number
  review_count: number
  source: string
  trust_score: number
  created_at: string
  updated_at: string
}

export interface AdminAcademyDetail {
  id: string
  name: string
  description: string | null
  address: string
  address_detail: string | null
  phone: string | null
  website: string | null
  operating_hours: string | null
  target_ages: string | null
  capacity: string | null
  age_min: number | null
  age_max: number | null
  cost_info: string | null
  monthly_cost_min: number | null
  monthly_cost_max: number | null
  latitude: number
  longitude: number
  status: string
  source: string
  trust_score: number
  rating_avg: number
  review_count: number
  categories: { slug: string; name: string }[]
  created_at: string
  updated_at: string
}

export interface AdminReviewItem {
  id: string
  academy: { id: string; name: string }
  user: { id: string; nickname: string } | null
  rating: number
  content: string
  status: string
  report_count: number
  admin_note: string | null
  created_at: string
}

export interface BusinessRequestItem {
  id: string
  request_type: string
  status: string
  academy_id: string | null
  academy_name: string | null
  requester_name: string
  requester_phone: string
  requester_email: string | null
  admin_note: string | null
  request_data: Record<string, unknown>
  request_reason: string | null
  created_at: string
}

// --- API calls ---

export function getDashboard(): Promise<ApiResponse<DashboardData>> {
  return adminRequest('/admin/dashboard')
}

export function getAdminAcademies(params: {
  q?: string
  status?: string
  sort?: string
  page?: number
  size?: number
}): Promise<PaginatedResponse<AdminAcademyItem>> {
  const query = new URLSearchParams()
  if (params.q) query.set('q', params.q)
  if (params.status) query.set('status', params.status)
  if (params.sort) query.set('sort', params.sort)
  if (params.page) query.set('page', String(params.page))
  if (params.size) query.set('size', String(params.size))
  return adminRequest(`/admin/academies?${query.toString()}`)
}

export function getAcademyDetail(
  id: string
): Promise<ApiResponse<AdminAcademyDetail>> {
  return adminRequest(`/admin/academies/${id}`)
}

export function updateAcademy(
  id: string,
  data: Partial<AdminAcademyDetail>
): Promise<ApiResponse<{ id: string; name: string; status: string; updated_at: string }>> {
  return adminRequest(`/admin/academies/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  })
}

export function deleteAcademy(
  id: string
): Promise<ApiResponse<null>> {
  return adminRequest(`/admin/academies/${id}`, { method: 'DELETE' })
}

export function getAdminReviews(params: {
  status?: string
  page?: number
  size?: number
}): Promise<PaginatedResponse<AdminReviewItem>> {
  const query = new URLSearchParams()
  if (params.status) query.set('status', params.status)
  if (params.page) query.set('page', String(params.page))
  if (params.size) query.set('size', String(params.size))
  return adminRequest(`/admin/reviews?${query.toString()}`)
}

export function updateReviewStatus(
  id: string,
  data: { status: string; admin_note?: string }
): Promise<ApiResponse<{ id: string; status: string; admin_note: string | null }>> {
  return adminRequest(`/admin/reviews/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })
}

export function getBusinessRequests(params: {
  type?: string
  status?: string
  page?: number
  size?: number
}): Promise<PaginatedResponse<BusinessRequestItem>> {
  const query = new URLSearchParams()
  if (params.type) query.set('type', params.type)
  if (params.status) query.set('status', params.status)
  if (params.page) query.set('page', String(params.page))
  if (params.size) query.set('size', String(params.size))
  return adminRequest(`/admin/requests?${query.toString()}`)
}

export function processBusinessRequest(
  id: string,
  data: { status: string; admin_note?: string }
): Promise<ApiResponse<{ id: string; status: string; admin_note: string | null; processed_at: string }>> {
  return adminRequest(`/admin/requests/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })
}

// --- Owner Claims ---

export interface OwnerClaimItem {
  id: string
  user_id: string
  user_nickname: string | null
  academy_id: string
  academy_name: string | null
  business_registration_url: string | null
  contact_phone: string | null
  contact_name: string | null
  verified: boolean
  admin_note: string | null
  created_at: string
}

export function getOwnerClaims(params: {
  page?: number
  size?: number
}): Promise<PaginatedResponse<OwnerClaimItem>> {
  const query = new URLSearchParams()
  if (params.page) query.set('page', String(params.page))
  if (params.size) query.set('size', String(params.size))
  return adminRequest(`/admin/owner-claims?${query.toString()}`)
}

export function processOwnerClaim(
  id: string,
  data: { action: 'approve' | 'reject'; admin_note?: string }
): Promise<ApiResponse<{ id: string; verified: boolean; admin_note: string | null }>> {
  return adminRequest(`/admin/owner-claims/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })
}

export function adminLogin(
  email: string,
  password: string
): Promise<ApiResponse<{ access_token: string; refresh_token: string; user: { id: string; email: string; role: string } }>> {
  return adminRequest('/auth/admin/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export function getAdminBlogReviews(): Promise<ApiResponse<{ items: Array<{
  id: string
  academy_id: string
  academy_name: string
  blog_url: string
  blog_title: string | null
  blog_summary: string | null
  blog_source: string | null
  status: string
  admin_note: string | null
  created_at: string
}> }>> {
  return adminRequest('/admin/blog-reviews')
}

export function processAdminBlogReview(
  id: string,
  data: { status: string; admin_note?: string; blog_title?: string; blog_summary?: string }
): Promise<ApiResponse<unknown>> {
  return adminRequest(`/admin/blog-reviews/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })
}
