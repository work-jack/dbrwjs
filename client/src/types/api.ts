export interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
}

export interface PaginationMeta {
  page: number
  size: number
  total_count: number
  total_pages: number
}

export interface PaginatedData<T> {
  items: T[]
  pagination: PaginationMeta
}

export interface PaginatedResponse<T> {
  success: boolean
  data: PaginatedData<T>
  message?: string
}

export interface ApiError {
  message: string
  code?: string
  status: number
}
