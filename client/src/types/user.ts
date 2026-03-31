export interface User {
  id: string
  nickname: string
  email?: string
  profile_image_url?: string | null
  oauth_provider: 'kakao' | 'naver'
  children: Child[]
  is_admin: boolean
  created_at: string
}

export interface Child {
  id: string
  nickname?: string | null
  birth_year: number
  grade?: string | null
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  expires_in: number
}
