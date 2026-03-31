export interface CostDetail {
  monthly_cost?: number | null
  sessions_per_week?: number | null
  label?: string | null
}

export interface OperationDetail {
  hours?: string | null
  target?: string | null
  capacity?: string | null
}

export interface Academy {
  id: string
  name: string
  categories: { slug: string; name: string; icon_url?: string | null }[]
  address: string
  lat: number
  lng: number
  phone?: string | null
  rating_avg: number
  review_count: number
  age_range?: string | null
  description?: string | null
  images: string[]
  cost?: CostDetail | null
  operation?: OperationDetail | null
  is_saved?: boolean
  has_trial_class?: boolean
  created_at: string
  recent_reviews?: ReviewBrief[]
}

export interface ReviewBrief {
  id: string
  user_nickname: string
  rating: number
  content: string
  created_at: string
}

export interface AcademySummary {
  id: string
  name: string
  categories: { slug: string; name: string; icon_url?: string | null }[]
  rating_avg: number
  review_count: number
  monthly_cost?: number | null
  cost_label?: string | null
  age_range?: string | null
  distance_m?: number | null
  address: string
  lat: number
  lng: number
  phone?: string | null
  thumbnail_url?: string | null
  is_saved?: boolean
  has_trial_class?: boolean
}

export interface MapAcademyItem {
  id: string
  name: string
  category_slugs: string[]
  rating_avg: number
  lat: number
  lng: number
}

export interface Category {
  slug: string
  name: string
  icon_url?: string | null
}

export interface SearchParams {
  query?: string
  category?: string
  categories?: string[]
  ageMin?: number
  ageMax?: number
  sort?: 'distance' | 'rating' | 'cost'
  lat?: number
  lng?: number
  radius?: number
  page?: number
  limit?: number
}


export interface MapBounds {
  swLat: number
  swLng: number
  neLat: number
  neLng: number
}

export interface MapSearchParams extends MapBounds {
  category?: string
  ageMin?: number
  ageMax?: number
}
