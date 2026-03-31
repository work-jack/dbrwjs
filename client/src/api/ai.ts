import { apiClient } from './client'
import type { ApiResponse } from '@/types/api'
import type { AiRecommendation, SurveyData } from '@/types/ai'

export function getRecommendation(
  childId: string
): Promise<ApiResponse<AiRecommendation>> {
  return apiClient.get(`/ai/recommendation/${childId}`)
}

export function submitSurvey(
  data: SurveyData
): Promise<ApiResponse<AiRecommendation>> {
  return apiClient.post('/ai/recommend', data)
}
