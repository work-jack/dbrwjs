export interface Academy {
  id: string
  name: string
  categories: { slug: string; name: string; icon_url?: string | null }[]
  address: string
  region_depth1?: string
  region_depth2?: string
  region_depth3?: string
  lat: number
  lng: number
  phone?: string
  rating_avg: number
  review_count: number
  monthly_cost_min?: number | null
  monthly_cost_max?: number | null
  cost_info?: string | null
  cost_label?: string | null
  target_ages?: string | null
  age_min?: number | null
  age_max?: number | null
  operating_hours?: string | null
  capacity?: number | null
  description?: string | null
  images: string[]
  is_saved?: boolean
  has_trial_class?: boolean
  distance_m?: number | null
  created_at: string
  updated_at: string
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
