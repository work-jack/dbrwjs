import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getCategories } from '@/api/academies'
import { useSearchStore } from '@/stores/searchStore'
import { useLocationStore } from '@/stores/locationStore'
import { useChildStore } from '@/stores/childStore'
import type { Category } from '@/types/academy'

const FALLBACK_CATEGORIES: Category[] = [
  { slug: 'arts_sports', name: '예체능' },
  { slug: 'korean', name: '국어' },
  { slug: 'math', name: '수학' },
  { slug: 'english', name: '영어' },
  { slug: 'language_dev', name: '언어발달' },
  { slug: 'coding', name: '코딩' },
  { slug: 'science', name: '과학' },
  { slug: 'music', name: '음악' },
  { slug: 'art', name: '미술' },
  { slug: 'physical', name: '체육' },
  { slug: 'development_center', name: '발달센터' },
  { slug: 'play_class', name: '놀이교실' },
  { slug: 'sensory', name: '감각통합' },
  { slug: 'infant_physical', name: '영유아체육' },
]

const SORT_OPTIONS = [
  { value: 'distance' as const, label: '거리순' },
  { value: 'rating' as const, label: '평점순' },
  { value: 'cost' as const, label: '비용순' },
]

const RADIUS_OPTIONS = [
  { value: 500, label: '500m' },
  { value: 1000, label: '1km' },
  { value: 2000, label: '2km' },
  { value: 3000, label: '3km' },
  { value: 5000, label: '5km' },
]

const CATEGORY_ACTIVE_COLORS: Record<string, string> = {
  math: 'border-blue-500 bg-blue-500 text-white',
  english: 'border-green-500 bg-green-500 text-white',
  art: 'border-pink-500 bg-pink-500 text-white',
  music: 'border-purple-500 bg-purple-500 text-white',
  physical: 'border-orange-500 bg-orange-500 text-white',
  coding: 'border-indigo-500 bg-indigo-500 text-white',
  science: 'border-teal-500 bg-teal-500 text-white',
  korean: 'border-amber-500 bg-amber-500 text-white',
  language_dev: 'border-cyan-500 bg-cyan-500 text-white',
  arts_sports: 'border-rose-500 bg-rose-500 text-white',
  development_center: 'border-emerald-500 bg-emerald-500 text-white',
  play_class: 'border-lime-500 bg-lime-500 text-white',
  sensory: 'border-violet-500 bg-violet-500 text-white',
  infant_physical: 'border-fuchsia-500 bg-fuchsia-500 text-white',
}

// 연령대별 카테고리 우선순위
const AGE_PRIORITY: Record<string, string[]> = {
  infant: ['development_center', 'play_class', 'sensory', 'infant_physical', 'language_dev'],
  preschool: ['arts_sports', 'art', 'music', 'physical', 'english'],
  elementary: ['math', 'english', 'korean', 'coding', 'science'],
  highschool: ['math', 'english', 'korean', 'science'],
}

function getAgeGroup(age: number): string | null {
  if (age >= 0 && age <= 3) return 'infant'
  if (age >= 4 && age <= 7) return 'preschool'
  if (age >= 8 && age <= 13) return 'elementary'
  if (age >= 14 && age <= 19) return 'highschool'
  return null
}

function sortCategoriesByAge(categories: Category[], childAge: number | null): Category[] {
  if (childAge === null) return categories
  const ageGroup = getAgeGroup(childAge)
  if (!ageGroup) return categories
  const priority = AGE_PRIORITY[ageGroup]
  if (!priority) return categories

  return [...categories].sort((a, b) => {
    const aIdx = priority.indexOf(a.slug)
    const bIdx = priority.indexOf(b.slug)
    // 우선순위 목록에 있으면 그 순서대로, 없으면 뒤로
    const aPri = aIdx >= 0 ? aIdx : priority.length + 1
    const bPri = bIdx >= 0 ? bIdx : priority.length + 1
    return aPri - bPri
  })
}

// 미선택 시 모두 회색 통일
const INACTIVE_STYLE = 'border-gray-200 bg-white text-gray-600'
const DEFAULT_ACTIVE = 'border-gray-500 bg-gray-500 text-white'

const CURRENT_YEAR = new Date().getFullYear()

interface FilterBarProps {
  availableSlugs?: Set<string>
}

export default function FilterBar({ availableSlugs }: FilterBarProps) {
  const filters = useSearchStore((s) => s.filters)
  const toggleCategory = useSearchStore((s) => s.toggleCategory)
  const clearCategories = useSearchStore((s) => s.clearCategories)
  const setFilter = useSearchStore((s) => s.setFilter)

  const location = useLocationStore((s) => s.currentLocation)
  const setLocation = useLocationStore((s) => s.setLocation)

  const children = useChildStore((s) => s.children)

  // 첫 번째 자녀의 나이 계산
  const firstChildAge = useMemo(() => {
    if (children.length === 0) return null
    const first = children[0]
    return CURRENT_YEAR - first.birth_year
  }, [children])

  const { data } = useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
    staleTime: Infinity,
  })

  const raw = data?.data
  const allCategories: Category[] = Array.isArray(raw) ? raw : (raw as any)?.items ?? FALLBACK_CATEGORIES

  // availableSlugs가 있으면 해당 카테고리만 표시, 없으면 전체
  const filteredCategories = availableSlugs && availableSlugs.size > 0
    ? allCategories.filter((cat) => availableSlugs.has(cat.slug))
    : allCategories

  // 자녀 나이 기반 카테고리 순서 정렬
  const categories = useMemo(
    () => sortCategoriesByAge(filteredCategories, firstChildAge),
    [filteredCategories, firstChildAge]
  )

  const currentRadius = location?.radius ?? 3000

  const handleRadiusChange = (radius: number) => {
    if (location) {
      setLocation({ ...location, radius })
    }
  }

  return (
    <div className="flex flex-col gap-2 px-4 py-2">
      {/* Category chips - 복수 선택 가능 */}
      <div className="flex flex-wrap gap-1.5">
        <button
          type="button"
          onClick={clearCategories}
          className={`flex h-[34px] items-center rounded-full border px-3 text-xs font-medium transition-all active:scale-95 ${
            filters.categories.length === 0
              ? 'border-blue-500 bg-blue-500 text-white shadow-sm'
              : INACTIVE_STYLE
          }`}
        >
          전체
        </button>
        {categories.map((cat) => {
          const isActive = filters.categories.includes(cat.slug)
          const activeColor = CATEGORY_ACTIVE_COLORS[cat.slug] ?? DEFAULT_ACTIVE
          return (
            <button
              key={cat.slug}
              type="button"
              onClick={() => toggleCategory(cat.slug)}
              className={`flex h-[34px] items-center rounded-full border px-3 text-xs font-medium transition-all active:scale-95 ${
                isActive ? `${activeColor} shadow-sm` : INACTIVE_STYLE
              }`}
            >
              {cat.name}
            </button>
          )
        })}
      </div>

      {/* Sort + Radius */}
      <div className="flex items-center gap-2">
        <select
          value={filters.sort}
          onChange={(e) =>
            setFilter('sort', e.target.value as 'distance' | 'rating' | 'cost')
          }
          className="h-[34px] rounded-lg border border-gray-200 bg-white px-3 text-xs text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-400"
        >
          {SORT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>

        <select
          value={currentRadius}
          onChange={(e) => handleRadiusChange(Number(e.target.value))}
          className="h-[34px] rounded-lg border border-gray-200 bg-white px-3 text-xs text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-400"
        >
          {RADIUS_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              반경 {opt.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  )
}
