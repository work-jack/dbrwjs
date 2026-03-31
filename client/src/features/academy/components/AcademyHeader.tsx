import StarRating from '@/shared/components/StarRating'
import type { Academy } from '@/types/academy'

interface AcademyHeaderProps {
  academy: Academy
}

const CATEGORY_STYLES: Record<string, { bg: string; text: string }> = {
  수학: { bg: 'bg-blue-50', text: 'text-blue-700' },
  영어: { bg: 'bg-green-50', text: 'text-green-700' },
  미술: { bg: 'bg-pink-50', text: 'text-pink-700' },
  음악: { bg: 'bg-purple-50', text: 'text-purple-700' },
  체육: { bg: 'bg-orange-50', text: 'text-orange-700' },
  코딩: { bg: 'bg-indigo-50', text: 'text-indigo-700' },
  과학: { bg: 'bg-teal-50', text: 'text-teal-700' },
  발달센터: { bg: 'bg-emerald-50', text: 'text-emerald-700' },
  놀이교실: { bg: 'bg-lime-50', text: 'text-lime-700' },
  감각통합: { bg: 'bg-violet-50', text: 'text-violet-700' },
  영유아체육: { bg: 'bg-fuchsia-50', text: 'text-fuchsia-700' },
}

const DEFAULT_CAT_STYLE = { bg: 'bg-blue-50', text: 'text-blue-600' }

export default function AcademyHeader({ academy }: AcademyHeaderProps) {
  const ageText =
    academy.age_min != null && academy.age_max != null
      ? `${academy.age_min}세 ~ ${academy.age_max}세`
      : academy.age_min != null
        ? `${academy.age_min}세 이상`
        : academy.age_max != null
          ? `${academy.age_max}세 이하`
          : null

  return (
    <div className="px-4 pt-5 pb-1">
      <div className="flex items-center gap-2">
        <h1 className="text-xl font-bold text-gray-900">{academy.name}</h1>
        {academy.has_trial_class && (
          <span className="shrink-0 rounded-full bg-green-100 px-2.5 py-1 text-xs font-medium text-green-700">
            체험수업 가능
          </span>
        )}
      </div>

      <div className="mt-2">
        <StarRating
          rating={academy.rating_avg}
          size="md"
          showValue
          count={academy.review_count}
        />
      </div>

      <div className="mt-3 flex flex-wrap gap-1.5">
        {academy.categories.map((cat) => {
          const style = CATEGORY_STYLES[cat.name] ?? DEFAULT_CAT_STYLE
          return (
            <span
              key={cat.slug}
              className={`rounded-full px-2.5 py-1 text-xs font-medium ${style.bg} ${style.text}`}
            >
              {cat.name}
            </span>
          )
        })}
      </div>

      {ageText && (
        <p className="mt-2.5 flex items-center gap-1.5 text-sm text-gray-500">
          <svg className="h-4 w-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
          </svg>
          대상 연령: {ageText}
        </p>
      )}
    </div>
  )
}
