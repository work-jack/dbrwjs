import { useNavigate } from 'react-router-dom'
import type { AcademySummary } from '@/types/academy'

interface AcademyCardProps {
  academy: AcademySummary
  variant?: 'card' | 'list'
}

const CATEGORY_STYLES: Record<string, { bg: string; text: string; thumbBg: string; emoji: string }> = {
  수학: { bg: 'bg-blue-50', text: 'text-blue-700', thumbBg: 'bg-blue-100', emoji: '📐' },
  영어: { bg: 'bg-green-50', text: 'text-green-700', thumbBg: 'bg-green-100', emoji: '🔤' },
  미술: { bg: 'bg-pink-50', text: 'text-pink-700', thumbBg: 'bg-pink-100', emoji: '🎨' },
  음악: { bg: 'bg-purple-50', text: 'text-purple-700', thumbBg: 'bg-purple-100', emoji: '🎵' },
  체육: { bg: 'bg-orange-50', text: 'text-orange-700', thumbBg: 'bg-orange-100', emoji: '⚽' },
  코딩: { bg: 'bg-indigo-50', text: 'text-indigo-700', thumbBg: 'bg-indigo-100', emoji: '💻' },
  과학: { bg: 'bg-teal-50', text: 'text-teal-700', thumbBg: 'bg-teal-100', emoji: '🔬' },
  발달센터: { bg: 'bg-emerald-50', text: 'text-emerald-700', thumbBg: 'bg-emerald-100', emoji: '🧒' },
  놀이교실: { bg: 'bg-lime-50', text: 'text-lime-700', thumbBg: 'bg-lime-100', emoji: '🎪' },
  감각통합: { bg: 'bg-violet-50', text: 'text-violet-700', thumbBg: 'bg-violet-100', emoji: '🧩' },
  영유아체육: { bg: 'bg-fuchsia-50', text: 'text-fuchsia-700', thumbBg: 'bg-fuchsia-100', emoji: '🤸' },
}

const DEFAULT_STYLE = { bg: 'bg-gray-50', text: 'text-gray-600', thumbBg: 'bg-gray-100', emoji: '📚' }

function getCategoryStyle(name: string) {
  return CATEGORY_STYLES[name] ?? DEFAULT_STYLE
}

function formatDistance(meters?: number | null): string {
  if (meters == null) return ''
  if (meters < 1000) return `${Math.round(meters)}m`
  return `${(meters / 1000).toFixed(1)}km`
}

export default function AcademyCard({ academy, variant = 'card' }: AcademyCardProps) {
  const navigate = useNavigate()

  const handleNavigate = () => {
    navigate(`/academy/${academy.id}`)
  }

  const handleCall = (e: React.MouseEvent) => {
    e.stopPropagation()
    if (academy.phone) {
      window.location.href = `tel:${academy.phone}`
    } else {
      navigate(`/academy/${academy.id}`)
    }
  }

  const handleDirections = (e: React.MouseEvent) => {
    e.stopPropagation()
    const url = `https://map.kakao.com/link/to/${encodeURIComponent(academy.name)},${academy.lat},${academy.lng}`
    window.open(url, '_blank')
  }

  const rating = academy.rating_avg ?? 0
  const reviewCount = academy.review_count ?? 0
  const categoryNames = academy.categories?.map((c) =>
    typeof c === 'string' ? c : c.name
  ) ?? []

  const firstCatName = categoryNames[0] ?? ''
  const style = getCategoryStyle(firstCatName)

  if (variant === 'list') {
    return (
      <button
        type="button"
        onClick={handleNavigate}
        className="flex w-full items-center gap-3 rounded-xl border border-gray-100 bg-white px-3 py-3 text-left shadow-sm transition-all active:scale-[0.98] active:bg-gray-50"
      >
        {academy.thumbnail_url ? (
          <img src={academy.thumbnail_url} alt="" className="h-14 w-14 shrink-0 rounded-xl object-cover" />
        ) : (
          <div className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-xl ${style.thumbBg}`}>
            <span className="text-xl">{style.emoji}</span>
          </div>
        )}
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1.5">
            <p className="truncate text-sm font-bold text-gray-900">{academy.name}</p>
            {academy.has_trial_class && (
              <span className="shrink-0 rounded bg-green-100 px-1.5 py-0.5 text-[10px] font-medium text-green-700">
                체험수업
              </span>
            )}
          </div>
          <div className="mt-0.5 flex items-center gap-1.5 text-xs text-gray-500">
            <span className="flex items-center gap-0.5">
              <svg className="h-3 w-3 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
              </svg>
              {rating.toFixed(1)}
            </span>
            <span>({reviewCount})</span>
            {academy.distance_m != null && (
              <>
                <span className="text-gray-300">|</span>
                <span>{formatDistance(academy.distance_m)}</span>
              </>
            )}
          </div>
        </div>
        {/* Chevron */}
        <svg className="h-4 w-4 shrink-0 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
        </svg>
      </button>
    )
  }

  return (
    <div className="rounded-2xl border border-gray-200 bg-white shadow-sm transition-all">
      <button
        type="button"
        onClick={handleNavigate}
        className="w-full text-left active:bg-gray-50/50"
      >
        {/* Thumbnail area */}
        <div className="flex items-start gap-3 p-4 pb-3">
          {academy.thumbnail_url ? (
            <img src={academy.thumbnail_url} alt="" className="h-16 w-16 shrink-0 rounded-xl object-cover" />
          ) : (
            <div className={`flex h-16 w-16 shrink-0 items-center justify-center rounded-xl ${style.thumbBg}`}>
              <span className="text-2xl">{style.emoji}</span>
            </div>
          )}
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-1.5">
              <p className="text-base font-bold text-gray-900">{academy.name}</p>
              {academy.has_trial_class && (
                <span className="shrink-0 rounded bg-green-100 px-1.5 py-0.5 text-[10px] font-medium text-green-700">
                  체험수업 가능
                </span>
              )}
            </div>

            {/* Rating + review count */}
            <div className="mt-1 flex items-center gap-1.5 text-sm">
              <svg className="h-4 w-4 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
              </svg>
              <span className="font-medium text-gray-900">{rating.toFixed(1)}</span>
              <span className="text-gray-400">({reviewCount})</span>
            </div>

            {/* Distance + cost */}
            <div className="mt-1 flex items-center gap-3 text-sm text-gray-500">
              {academy.distance_m != null && (
                <span className="flex items-center gap-1">
                  <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1115 0z" />
                  </svg>
                  {formatDistance(academy.distance_m)}
                </span>
              )}
              {academy.cost_label && (
                <span className="font-medium text-blue-600">
                  {academy.cost_label}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Category tags */}
        {categoryNames.length > 0 && (
          <div className="flex flex-wrap gap-1.5 px-4 pb-3">
            {categoryNames.map((name) => {
              const catStyle = getCategoryStyle(name)
              return (
                <span
                  key={name}
                  className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${catStyle.bg} ${catStyle.text}`}
                >
                  {name}
                </span>
              )
            })}
          </div>
        )}
      </button>

      {/* Action buttons */}
      <div className="flex gap-2 border-t border-gray-100 px-4 py-3">
        <button
          type="button"
          onClick={handleCall}
          className="flex h-[44px] flex-1 items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white text-sm font-medium text-gray-700 transition-colors active:bg-gray-100"
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 002.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 01-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 00-1.091-.852H4.5A2.25 2.25 0 002.25 4.5v2.25z" />
          </svg>
          전화
        </button>
        <button
          type="button"
          onClick={handleDirections}
          className="flex h-[44px] flex-1 items-center justify-center gap-2 rounded-xl border border-blue-200 bg-blue-50 text-sm font-medium text-blue-700 transition-colors active:bg-blue-100"
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 6.75V15m6-6v8.25m.503 3.498l4.875-2.437c.381-.19.622-.58.622-1.006V4.82c0-.836-.88-1.38-1.628-1.006l-3.869 1.934c-.317.159-.69.159-1.006 0L9.503 3.252a1.125 1.125 0 00-1.006 0L3.622 5.689C3.24 5.88 3 6.27 3 6.695V19.18c0 .836.88 1.38 1.628 1.006l3.869-1.934c.317-.159.69-.159 1.006 0l4.994 2.497c.317.158.69.158 1.006 0z" />
          </svg>
          길찾기
        </button>
      </div>
    </div>
  )
}
