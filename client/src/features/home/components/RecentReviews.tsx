import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getRecentReviews } from '@/api/reviews'

function maskName(name: string): string {
  if (name.length <= 1) return '*'
  return name[0] + '*'.repeat(name.length - 1)
}

function StarDisplay({ rating }: { rating: number }) {
  return (
    <div className="flex items-center gap-0.5">
      {Array.from({ length: 5 }, (_, i) => (
        <svg
          key={i}
          className={`h-3.5 w-3.5 ${i < rating ? 'text-amber-400' : 'text-gray-200'}`}
          fill="currentColor"
          viewBox="0 0 20 20"
        >
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      ))}
    </div>
  )
}

function ReviewCardSkeleton() {
  return (
    <div className="animate-pulse rounded-2xl border border-gray-100 bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between">
        <div className="h-4 w-12 rounded bg-gray-200" />
        <div className="h-4 w-20 rounded bg-gray-200" />
      </div>
      <div className="mt-1 h-3 w-24 rounded bg-gray-100" />
      <div className="mt-2 space-y-1.5">
        <div className="h-3.5 w-full rounded bg-gray-100" />
        <div className="h-3.5 w-2/3 rounded bg-gray-100" />
      </div>
    </div>
  )
}

export default function RecentReviews() {
  const navigate = useNavigate()

  const { data, isLoading } = useQuery({
    queryKey: ['recentReviews'],
    queryFn: getRecentReviews,
    staleTime: 60_000,
  })

  const raw = data?.data
  const reviews = Array.isArray(raw) ? raw : (raw as any)?.items ?? []

  if (isLoading) {
    return (
      <section>
        <h2 className="px-4 text-lg font-bold text-gray-900">최근 리뷰</h2>
        <div className="mt-3 flex flex-col gap-3 px-4">
          <ReviewCardSkeleton />
          <ReviewCardSkeleton />
          <ReviewCardSkeleton />
        </div>
      </section>
    )
  }

  if (reviews.length === 0) {
    return (
      <section>
        <h2 className="px-4 text-lg font-bold text-gray-900">최근 리뷰</h2>
        <div className="mt-6 py-6 text-center">
          <p className="text-sm text-gray-400">아직 등록된 리뷰가 없습니다.</p>
        </div>
      </section>
    )
  }

  return (
    <section>
      <h2 className="px-4 text-lg font-bold text-gray-900">최근 리뷰</h2>

      <div className="mt-3 flex flex-col gap-3 px-4">
        {reviews.map((review) => (
          <button
            key={review.id}
            type="button"
            onClick={() => navigate(`/academy/${review.academy_id}`)}
            className="rounded-2xl border border-gray-200 bg-white p-4 text-left shadow-sm transition-all active:scale-[0.98] active:bg-gray-50"
          >
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-gray-700">
                {maskName(review.user_nickname)}
              </span>
              <StarDisplay rating={review.rating} />
            </div>
            <p className="mt-1 text-xs font-medium text-blue-500">
              {review.academy_name}
            </p>
            <div className="mt-2 flex items-start gap-2">
              <p className="min-w-0 flex-1 line-clamp-2 text-sm leading-relaxed text-gray-600">
                {review.content}
              </p>
              {/* Chevron for tappability */}
              <svg
                className="mt-0.5 h-4 w-4 shrink-0 text-gray-300"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                strokeWidth={2}
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M8.25 4.5l7.5 7.5-7.5 7.5"
                />
              </svg>
            </div>
          </button>
        ))}
      </div>
    </section>
  )
}
