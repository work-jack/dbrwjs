import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getAcademyReviews } from '@/api/reviews'
import ReviewItem from './ReviewItem'

const INITIAL_COUNT = 3

interface ReviewSectionProps {
  academyId: string
  reviewCount: number
  onWriteReview?: () => void
}

function ReviewSkeleton() {
  return (
    <div className="animate-pulse py-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="h-4 w-12 rounded bg-gray-200" />
          <div className="h-3 w-16 rounded bg-gray-100" />
        </div>
        <div className="h-4 w-20 rounded bg-gray-200" />
      </div>
      <div className="mt-2 space-y-1.5">
        <div className="h-3.5 w-full rounded bg-gray-100" />
        <div className="h-3.5 w-3/4 rounded bg-gray-100" />
      </div>
    </div>
  )
}

export default function ReviewSection({
  academyId,
  reviewCount,
  onWriteReview,
}: ReviewSectionProps) {
  const [expanded, setExpanded] = useState(false)

  const { data, isLoading, isError } = useQuery({
    queryKey: ['academyReviews', academyId, expanded],
    queryFn: () => getAcademyReviews(academyId, 1, 'latest', expanded ? 100 : 5),
    enabled: !!academyId,
    staleTime: 30_000,
  })

  const reviews = data?.data?.items ?? []
  const totalCount = data?.data?.total_count ?? reviewCount
  const visibleReviews = expanded ? reviews : reviews.slice(0, INITIAL_COUNT)
  const hasMore = reviews.length > INITIAL_COUNT && !expanded

  if (isLoading) {
    return (
      <section className="px-4 py-4">
        <div className="flex items-center gap-2">
          <svg className="h-5 w-5 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.087.16 2.185.283 3.293.369V21l4.076-4.076a1.526 1.526 0 011.037-.443 48.282 48.282 0 005.68-.494c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
          </svg>
          <h2 className="text-base font-bold text-gray-900">
            리뷰 <span className="text-gray-400">{reviewCount}</span>
          </h2>
        </div>
        <div className="divide-y divide-gray-100">
          <ReviewSkeleton />
          <ReviewSkeleton />
          <ReviewSkeleton />
        </div>
      </section>
    )
  }

  if (isError) {
    return (
      <section className="px-4 py-5">
        <div className="flex items-center gap-2">
          <svg className="h-5 w-5 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.087.16 2.185.283 3.293.369V21l4.076-4.076a1.526 1.526 0 011.037-.443 48.282 48.282 0 005.68-.494c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
          </svg>
          <h2 className="text-base font-bold text-gray-900">
            리뷰 <span className="text-gray-400">{reviewCount}</span>
          </h2>
        </div>
        <div className="mt-6 py-6 text-center">
          <p className="text-sm text-gray-400">
            리뷰를 불러오지 못했습니다. 잠시 후 다시 시도해주세요.
          </p>
        </div>
      </section>
    )
  }

  const writeButton = onWriteReview ? (
    <button
      type="button"
      onClick={onWriteReview}
      className="flex min-h-[36px] items-center gap-1 rounded-lg bg-blue-500 px-3 text-xs font-medium text-white active:bg-blue-600"
    >
      <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
      </svg>
      리뷰 작성
    </button>
  ) : null

  if (reviews.length === 0) {
    return (
      <section className="px-4 py-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <svg className="h-5 w-5 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.087.16 2.185.283 3.293.369V21l4.076-4.076a1.526 1.526 0 011.037-.443 48.282 48.282 0 005.68-.494c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
            </svg>
            <h2 className="text-base font-bold text-gray-900">
              리뷰 <span className="text-gray-400">0</span>
            </h2>
          </div>
          {writeButton}
        </div>
        <div className="mt-6 py-6 text-center">
          <p className="text-sm text-gray-400">
            아직 리뷰가 없습니다. 첫 번째 리뷰를 작성해보세요!
          </p>
        </div>
      </section>
    )
  }

  return (
    <section className="px-4 py-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <svg className="h-5 w-5 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.087.16 2.185.283 3.293.369V21l4.076-4.076a1.526 1.526 0 011.037-.443 48.282 48.282 0 005.68-.494c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
          </svg>
          <h2 className="text-base font-bold text-gray-900">
            리뷰 <span className="text-gray-400">{totalCount}</span>
          </h2>
        </div>
        {writeButton}
      </div>
      <div className="divide-y divide-gray-100">
        {visibleReviews.map((review) => (
          <ReviewItem key={review.id} review={review} />
        ))}
      </div>
      {hasMore && (
        <button
          type="button"
          onClick={() => setExpanded(true)}
          className="mt-2 flex min-h-[44px] w-full items-center justify-center rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
        >
          전체보기
        </button>
      )}
    </section>
  )
}
