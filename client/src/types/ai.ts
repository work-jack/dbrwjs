export interface SurveyData {
  child_id: string
  child_gender?: string
  child_personality: string[]
  learning_style?: string
  interests: string[]
  concerns: string[]
  education_priority?: string
  preferred_style?: string
  budget_range?: string
}

export interface CategoryRecommendation {
  slug: string
  name: string
  reason: string
}

export interface AiRecommendation {
  id: string
  child_id: string
  child_age: number
  child_grade: string | null
  interests: string[]
  concerns: string[]
  recommended_categories: CategoryRecommendation[]
  advice: string
  created_at: string
  can_retry: boolean
  retry_available_at: string | null
}
