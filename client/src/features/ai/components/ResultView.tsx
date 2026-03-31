import { useNavigate } from 'react-router-dom'
import type { AiRecommendation } from '@/types/ai'

interface ResultViewProps {
  recommendation: AiRecommendation
  onBack: () => void
  onRetry?: () => void
}

const CATEGORY_ICONS: Record<string, string> = {
  arts_sports: '🎭',
  language_dev: '🗣️',
  korean: '📖',
  math: '🔢',
  english: '🔤',
  coding: '💻',
  science: '🔬',
  music: '🎵',
  art: '🎨',
  physical: '⚽',
  etc: '📌',
}

const CATEGORY_COLORS: Record<string, string> = {
  arts_sports: 'from-pink-500 to-rose-500',
  language_dev: 'from-emerald-500 to-teal-500',
  korean: 'from-amber-500 to-orange-500',
  math: 'from-blue-500 to-indigo-500',
  english: 'from-violet-500 to-purple-500',
  coding: 'from-cyan-500 to-blue-500',
  science: 'from-green-500 to-emerald-500',
  music: 'from-fuchsia-500 to-pink-500',
  art: 'from-rose-500 to-red-500',
  physical: 'from-lime-500 to-green-500',
  etc: 'from-gray-500 to-slate-500',
}

function getRetryDaysRemaining(retryAvailableAt: string | null): number | null {
  if (!retryAvailableAt) return null
  const retryDate = new Date(retryAvailableAt)
  const now = new Date()
  return Math.max(
    1,
    Math.ceil((retryDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
  )
}

export default function ResultView({ recommendation, onBack, onRetry }: ResultViewProps) {
  const navigate = useNavigate()

  return (
    <div className="px-4 pt-2 pb-8">
      <div className="mb-6 text-center">
        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-blue-50">
          <svg
            className="h-8 w-8 text-blue-500"
            fill="currentColor"
            viewBox="0 0 24 24"
          >
            <path d="M12 2l2.09 6.26L20.18 10l-6.09 1.74L12 18l-2.09-6.26L3.82 10l6.09-1.74L12 2z" />
          </svg>
        </div>
        <h2 className="mt-3 text-lg font-bold text-gray-900">
          AI 맞춤 추천 결과
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          {recommendation.child_age}세
          {recommendation.child_grade
            ? ` / ${recommendation.child_grade}`
            : ''}{' '}
          아이를 위한 추천
        </p>
      </div>

      {/* Recommended categories */}
      <div className="flex flex-col gap-4">
        {recommendation.recommended_categories.map((cat, index) => (
          <div
            key={cat.slug}
            className="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm"
          >
            <div
              className={`bg-gradient-to-r ${CATEGORY_COLORS[cat.slug] ?? 'from-blue-500 to-indigo-500'} px-4 py-3`}
            >
              <div className="flex items-center gap-2">
                <span className="text-xl">
                  {CATEGORY_ICONS[cat.slug] ?? '📌'}
                </span>
                <div>
                  <p className="text-xs font-medium text-white/80">
                    추천 {index + 1}
                  </p>
                  <p className="text-base font-bold text-white">{cat.name}</p>
                </div>
              </div>
            </div>
            <div className="p-4">
              <p className="text-sm leading-relaxed text-gray-600">
                {cat.reason}
              </p>
              <button
                type="button"
                onClick={() => navigate(`/search?category=${cat.slug}`)}
                className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-xl border border-blue-200 bg-blue-50 py-2.5 text-sm font-semibold text-blue-600 active:bg-blue-100"
              >
                <svg
                  className="h-4 w-4"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                  />
                </svg>
                주변 학원 검색
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Advice section */}
      <div className="mt-6 rounded-2xl border border-amber-200 bg-amber-50 p-4">
        <div className="flex items-center gap-2">
          <span className="text-lg">💡</span>
          <p className="text-sm font-bold text-amber-800">교육 조언</p>
        </div>
        <p className="mt-2 text-sm leading-relaxed text-amber-700">
          {recommendation.advice}
        </p>
      </div>

      {/* Retry section */}
      {recommendation.can_retry ? (
        onRetry ? (
          <button
            type="button"
            onClick={onRetry}
            className="mt-6 w-full rounded-xl bg-green-500 py-3 text-sm font-semibold text-white active:bg-green-600"
          >
            다시 추천받기
          </button>
        ) : null
      ) : (
        <div className="mt-6 rounded-xl bg-gray-50 px-4 py-3 text-center">
          <p className="text-sm text-gray-500">
            {(() => {
              const days = getRetryDaysRemaining(recommendation.retry_available_at)
              return days != null
                ? `${days}일 후 재추천 가능`
                : '30일마다 다시 추천받을 수 있습니다'
            })()}
          </p>
        </div>
      )}

      {/* Disclaimer */}
      <p className="mt-6 text-center text-xs leading-relaxed text-gray-400">
        AI 추천은 참고용이며 전문가 상담을 권장합니다.
        <br />
        매월 다시 추천받을 수 있습니다.
      </p>

      {/* Back button */}
      <button
        type="button"
        onClick={onBack}
        className="mt-4 w-full rounded-xl border border-gray-200 py-3 text-sm font-medium text-gray-600 active:bg-gray-50"
      >
        다른 자녀 추천받기
      </button>
    </div>
  )
}
