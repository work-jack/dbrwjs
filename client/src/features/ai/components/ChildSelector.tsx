import { useNavigate } from 'react-router-dom'
import type { Child } from '@/types/user'
import type { AiRecommendation } from '@/types/ai'

interface ChildRecommendationInfo {
  hasRecommendation: boolean
  canRetry: boolean
  daysRemaining: number | null
}

interface ChildSelectorProps {
  children: Child[]
  recommendationMap: Map<string, AiRecommendation>
  onSelect: (child: Child) => void
  onViewResult: (child: Child) => void
}

function getChildRecommendationInfo(
  childId: string,
  recommendationMap: Map<string, AiRecommendation>
): ChildRecommendationInfo {
  const rec = recommendationMap.get(childId)
  if (!rec) {
    return { hasRecommendation: false, canRetry: false, daysRemaining: null }
  }
  if (rec.can_retry) {
    return { hasRecommendation: true, canRetry: true, daysRemaining: null }
  }
  // Calculate days remaining from retry_available_at
  let daysRemaining: number | null = null
  if (rec.retry_available_at) {
    const retryDate = new Date(rec.retry_available_at)
    const now = new Date()
    daysRemaining = Math.max(
      1,
      Math.ceil((retryDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
    )
  }
  return { hasRecommendation: true, canRetry: false, daysRemaining }
}

export default function ChildSelector({
  children,
  recommendationMap,
  onSelect,
  onViewResult,
}: ChildSelectorProps) {
  const navigate = useNavigate()
  const currentYear = new Date().getFullYear()

  if (children.length === 0) {
    return (
      <div className="flex flex-col items-center px-4 pt-8">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gray-100">
          <svg
            className="h-10 w-10 text-gray-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"
            />
          </svg>
        </div>
        <p className="mt-4 text-center text-lg font-semibold text-gray-900">
          등록된 자녀가 없습니다
        </p>
        <p className="mt-2 text-center text-sm text-gray-500">
          자녀를 먼저 등록해주세요
        </p>
        <button
          type="button"
          onClick={() => navigate('/my/child')}
          className="mt-6 rounded-xl bg-blue-500 px-6 py-3 text-sm font-semibold text-white active:bg-blue-600"
        >
          자녀 등록하기
        </button>
      </div>
    )
  }

  return (
    <div className="px-4 pt-2">
      <h2 className="text-lg font-bold text-gray-900">
        추천받을 자녀를 선택해주세요
      </h2>
      <p className="mt-1 text-sm text-gray-500">
        자녀별로 맞춤 교육을 추천해드려요
      </p>

      <div className="mt-6 flex flex-col gap-3">
        {children.map((child) => {
          const age = currentYear - child.birth_year
          const info = getChildRecommendationInfo(child.id, recommendationMap)

          return (
            <div
              key={child.id}
              className="flex items-center justify-between rounded-2xl border border-gray-200 bg-white p-4 shadow-sm"
            >
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-50">
                  <svg
                    className="h-6 w-6 text-blue-500"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={1.5}
                      d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
                    />
                  </svg>
                </div>
                <div>
                  <p className="font-semibold text-gray-900">
                    {child.nickname || `${age}세 아이`}
                  </p>
                  <p className="text-sm text-gray-500">
                    {age}세{child.grade ? ` / ${child.grade}` : ''}
                  </p>
                </div>
              </div>

              <div className="flex flex-col items-end gap-1">
                {info.hasRecommendation ? (
                  <>
                    <button
                      type="button"
                      onClick={() => onViewResult(child)}
                      className="rounded-xl bg-gray-100 px-4 py-2.5 text-sm font-semibold text-gray-700 active:bg-gray-200"
                    >
                      결과 보기
                    </button>
                    {info.canRetry ? (
                      <button
                        type="button"
                        onClick={() => onSelect(child)}
                        className="rounded-xl bg-green-500 px-4 py-2 text-xs font-semibold text-white active:bg-green-600"
                      >
                        다시 추천받기
                      </button>
                    ) : info.daysRemaining != null ? (
                      <p className="text-xs text-gray-400">
                        {info.daysRemaining}일 후 재추천 가능
                      </p>
                    ) : null}
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={() => onSelect(child)}
                    className="rounded-xl bg-blue-500 px-4 py-2.5 text-sm font-semibold text-white active:bg-blue-600"
                  >
                    추천 시작
                  </button>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
