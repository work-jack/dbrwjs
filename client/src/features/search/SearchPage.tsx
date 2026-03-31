import { useEffect, useState, useCallback, useMemo, useRef } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { useSearchStore } from '@/stores/searchStore'
import { useAcademySearch } from './hooks/useAcademySearch'
import FilterBar from './components/FilterBar'
import MapView from './components/MapView'
import AcademyList from './components/AcademyList'

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  const setQuery = useSearchStore((s) => s.setQuery)
  const setFilter = useSearchStore((s) => s.setFilter)
  const query = useSearchStore((s) => s.query)

  const [localQuery, setLocalQuery] = useState('')
  const [hoveredAcademyId, setHoveredAcademyId] = useState<string | null>(null)

  useEffect(() => {
    const q = searchParams.get('q') ?? ''
    const category = searchParams.get('category')
    if (q) {
      setQuery(q)
      setLocalQuery(q)
    }
    if (category) {
      setFilter('categories', [category])
    }
  }, [searchParams, setQuery, setFilter])

  useEffect(() => {
    setLocalQuery(query)
  }, [query])

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault()
      const trimmed = localQuery.trim()
      setQuery(trimmed)
      navigate(`/search?q=${encodeURIComponent(trimmed)}`, { replace: true })
    },
    [localQuery, setQuery, navigate]
  )

  const { data, isLoading } = useAcademySearch()

  const academies = data?.data.items ?? []
  const total = data?.data.pagination.total_count ?? 0

  // 카테고리 필터가 "전체"일 때만 available 목록 갱신
  // 카테고리 선택 중에는 이전 목록 유지 (선택하면 결과가 줄어서 다른 카테고리가 사라지는 것 방지)
  const filters = useSearchStore((s) => s.filters)
  const savedSlugsRef = useRef<Set<string>>(new Set())

  const availableCategorySlugs = useMemo(() => {
    if (filters.categories.length === 0) {
      // 전체 검색일 때만 카테고리 목록 갱신
      const slugs = new Set<string>()
      for (const academy of academies) {
        if (academy.categories) {
          for (const cat of academy.categories) {
            const slug = typeof cat === 'string' ? cat : cat.slug
            if (slug) slugs.add(slug)
          }
        }
      }
      savedSlugsRef.current = slugs
      return slugs
    }
    // 카테고리 선택 중에는 이전 목록 유지
    return savedSlugsRef.current
  }, [academies, filters.categories])

  return (
    <div className="flex min-h-[100dvh] flex-col">
      {/* Search bar */}
      <form onSubmit={handleSubmit} className="shrink-0 px-4 pt-2 pb-1">
        <div className="relative">
          <svg
            className="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            strokeWidth={2}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
          <input
            type="search"
            value={localQuery}
            onChange={(e) => setLocalQuery(e.target.value)}
            placeholder="학원, 과외, 스터디 검색"
            className="h-[44px] w-full rounded-xl bg-gray-100 pl-11 pr-4 text-base text-gray-900 placeholder:text-gray-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
          />
        </div>
      </form>

      {/* Filter bar - 현재 검색 결과의 카테고리만 표시 */}
      <div className="shrink-0">
        <FilterBar availableSlugs={availableCategorySlugs} />
      </div>

      {/* Map */}
      <div className="shrink-0">
        <MapView hoveredAcademyId={hoveredAcademyId} />
      </div>

      {/* Bottom sheet drag handle */}
      <div className="flex justify-center py-2">
        <div className="h-1 w-10 rounded-full bg-gray-300" />
      </div>

      {/* Academy list */}
      <div className="min-h-0 flex-1">
        <AcademyList
          academies={academies}
          total={total}
          isLoading={isLoading}
          onHoverAcademy={setHoveredAcademyId}
        />
      </div>
    </div>
  )
}
