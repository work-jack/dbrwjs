import { apiClient } from './client'
import type {
  Academy,
  AcademySummary,
  Category,
  SearchParams,
  MapSearchParams,
} from '@/types/academy'
import type { PaginatedResponse, ApiResponse } from '@/types/api'

function toQuery(params: Record<string, unknown>): string {
  const entries = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== null
  )
  if (entries.length === 0) return ''
  const qs = new URLSearchParams(
    entries.map(([k, v]) => [k, String(v)])
  ).toString()
  return `?${qs}`
}

export function searchAcademies(
  params: SearchParams
): Promise<PaginatedResponse<AcademySummary>> {
  // 프론트 파라미터명을 백엔드 형식으로 변환
  const sortMap: Record<string, string> = {
    distance: 'distance_asc',
    rating: 'rating_desc',
    cost: 'cost_asc',
  }
  const query: Record<string, unknown> = {
    q: params.query,
    category: params.category,
    age_min: params.ageMin,
    age_max: params.ageMax,
    sort: sortMap[params.sort ?? 'distance'] ?? 'distance_asc',
    lat: params.lat,
    lng: params.lng,
    radius: params.radius,
    page: params.page,
    size: params.limit,
  }
  return apiClient.get(`/academies${toQuery(query)}`)
}

export function getMapAcademies(
  params: MapSearchParams
): Promise<ApiResponse<AcademySummary[]>> {
  // 바운딩박스를 중심점+반경으로 변환 (백엔드 API 형식)
  const lat = (params.swLat + params.neLat) / 2
  const lng = (params.swLng + params.neLng) / 2
  const latDiff = Math.abs(params.neLat - params.swLat)
  const radius = Math.round(latDiff * 111000 / 2) // 위도 1도 ≈ 111km
  const query: Record<string, unknown> = {
    lat,
    lng,
    radius: Math.min(radius, 10000),
    category: params.category,
    age_min: params.ageMin,
    age_max: params.ageMax,
  }
  return apiClient.get(`/academies/map${toQuery(query)}`)
}

export function getPopularAcademies(
  lat: number,
  lng: number
): Promise<ApiResponse<AcademySummary[]>> {
  return apiClient.get(`/academies/popular?lat=${lat}&lng=${lng}`)
}

export function getAcademyDetail(
  id: string
): Promise<ApiResponse<Academy>> {
  return apiClient.get(`/academies/${id}`)
}

export function getCategories(): Promise<ApiResponse<Category[]>> {
  return apiClient.get('/categories')
}

export function toggleSaveAcademy(
  id: string
): Promise<ApiResponse<{ is_saved: boolean }>> {
  return apiClient.post(`/academies/${id}/save`)
}
