import { apiClient } from './client'
import type { ApiResponse } from '@/types/api'

export interface OwnerClaimRequest {
  academy_id: string
  business_registration_url: string
  contact_phone: string
  contact_name: string
}

export interface OwnerClaimResponse {
  id: string
  academy_id: string
  academy_name: string | null
  verified: boolean
  created_at: string
}

export interface OwnerClaimStatus {
  id: string
  academy_id: string
  academy_name: string | null
  verified: boolean
  admin_note: string | null
  created_at: string
}

export interface OwnerAcademy {
  id: string
  name: string
  description: string | null
  address: string
  phone: string | null
  operating_hours: string | null
  cost_info: string | null
  monthly_cost_min: number | null
  monthly_cost_max: number | null
  has_trial_class: boolean
  has_shuttle: boolean
  target_ages: string | null
  age_min: number | null
  age_max: number | null
}

export interface OwnerAcademyUpdateRequest {
  description?: string
  operating_hours?: string
  cost_info?: string
  monthly_cost_min?: number
  monthly_cost_max?: number
  has_trial_class?: boolean
  has_shuttle?: boolean
  target_ages?: string
  age_min?: number
  age_max?: number
}

export function claimAcademy(
  data: OwnerClaimRequest
): Promise<ApiResponse<OwnerClaimResponse>> {
  return apiClient.post('/v1/owner/claim', data)
}

export function getClaimStatus(): Promise<ApiResponse<OwnerClaimStatus[]>> {
  return apiClient.get('/v1/owner/claim/status')
}

export function getMyAcademy(): Promise<ApiResponse<OwnerAcademy[]>> {
  return apiClient.get('/v1/owner/academy')
}

export function updateMyAcademy(
  academyId: string,
  data: OwnerAcademyUpdateRequest
): Promise<ApiResponse<OwnerAcademy>> {
  return apiClient.put(`/v1/owner/academy?academy_id=${academyId}`, data)
}
