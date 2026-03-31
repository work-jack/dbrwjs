import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getCategories } from '@/api/academies'
import { useChildStore } from '@/stores/childStore'
import type { Category } from '@/types/academy'

const CURRENT_YEAR = new Date().getFullYear()

const FALLBACK_CATEGORIES: Category[] = [
  { slug: 'arts', name: '예체능' },
  { slug: 'korean', name: '국어' },
  { slug: 'math', name: '수학' },
  { slug: 'english', name: '영어' },
  { slug: 'language-dev', name: '언어발달' },
  { slug: 'coding', name: '코딩' },
  { slug: 'science', name: '과학' },
  { slug: 'music', name: '음악' },
  { slug: 'art', name: '미술' },
  { slug: 'sports', name: '체육' },
  { slug: 'development_center', name: '발달센터' },
  { slug: 'play_class', name: '놀이교실' },
  { slug: 'sensory', name: '감각통합' },
  { slug: 'infant_physical', name: '영유아체육' },
]

const CATEGORY_COLORS: Record<string, string> = {
  arts: 'bg-pink-50 text-pink-700 border-pink-200',
  korean: 'bg-amber-50 text-amber-700 border-amber-200',
  math: 'bg-blue-50 text-blue-700 border-blue-200',
  english: 'bg-green-50 text-green-700 border-green-200',
  'language-dev': 'bg-purple-50 text-purple-700 border-purple-200',
  coding: 'bg-cyan-50 text-cyan-700 border-cyan-200',
  science: 'bg-teal-50 text-teal-700 border-teal-200',
  music: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  art: 'bg-rose-50 text-rose-700 border-rose-200',
  sports: 'bg-orange-50 text-orange-700 border-orange-200',
  development_center: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  play_class: 'bg-lime-50 text-lime-700 border-lime-200',
  sensory: 'bg-violet-50 text-violet-700 border-violet-200',
  infant_physical: 'bg-fuchsia-50 text-fuchsia-700 border-fuchsia-200',
}

const DEFAULT_CHIP = 'bg-gray-50 text-gray-700 border-gray-200'

// 연령대별 카테고리 우선순위
const AGE_PRIORITY: Record<string, string[]> = {
  infant: ['development_center', 'play_class', 'sensory', 'infant_physical', 'language-dev'],
  preschool: ['arts', 'art', 'music', 'sports', 'english'],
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
    const aPri = aIdx >= 0 ? aIdx : priority.length + 1
    const bPri = bIdx >= 0 ? bIdx : priority.length + 1
    return aPri - bPri
  })
}

export default function CategoryChips() {
  const navigate = useNavigate()
  const children = useChildStore((s) => s.children)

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
  const allCategories = Array.isArray(raw) ? raw : (raw as any)?.items ?? FALLBACK_CATEGORIES

  const categories = useMemo(
    () => sortCategoriesByAge(allCategories, firstChildAge),
    [allCategories, firstChildAge]
  )

  const handleChipClick = (slug: string) => {
    navigate(`/search?category=${encodeURIComponent(slug)}`)
  }

  return (
    <div className="no-scrollbar flex gap-2 overflow-x-auto px-4 py-1">
      {categories.map((cat) => (
        <button
          key={cat.slug}
          type="button"
          onClick={() => handleChipClick(cat.slug)}
          className={`flex h-[44px] shrink-0 items-center rounded-full border px-4 text-sm font-medium transition-colors active:scale-95 ${CATEGORY_COLORS[cat.slug] ?? DEFAULT_CHIP}`}
        >
          {(cat as any).icon ? `${(cat as any).icon} ` : ''}
          {cat.name}
        </button>
      ))}
    </div>
  )
}
