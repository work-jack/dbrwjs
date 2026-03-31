export interface ReviewUser {
  id: string
  nickname: string
}

export interface Review {
  id: string
  academy_id?: string
  academy?: { id: string; name: string }
  user?: ReviewUser | null
  user_nickname?: string
  rating: number
  content: string
  photos: string[]
  child_age?: number | null
  child_grade?: string | null
  comment_count?: number
  created_at: string
  updated_at: string
}

export interface ReviewCreateData {
  rating: number
  content: string
  child_age?: number | null
  child_grade?: string | null
}

export interface ReviewUpdateData {
  rating: number
  content: string
  child_age?: number | null
  child_grade?: string | null
}

export interface ReviewComment {
  id: string
  review_id: string
  user?: { id: string; nickname: string } | null
  user_id?: string
  user_nickname?: string
  content: string
  created_at: string
}
