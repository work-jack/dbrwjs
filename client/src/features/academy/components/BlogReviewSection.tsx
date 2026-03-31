import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getBlogReviews } from '@/api/blogReviews'
import { useAuthStore } from '@/stores/authStore'
import LoginPromptSheet from '@/features/auth/components/LoginPromptSheet'
import BlogReviewSubmitSheet from './BlogReviewSubmitSheet'
import type { BlogReview } from '@/types/blogReview'

function sourceIcon(source: string | null) {
  if (source === 'naver_blog') {
    return (
      <span className="inline-flex h-5 w-5 items-center justify-center rounded bg-green-500 text-[10px] font-bold text-white">
        N
      </span>
    )
  }
  if (source === 'tistory') {
    return (
      <span className="inline-flex h-5 w-5 items-center justify-center rounded bg-orange-500 text-[10px] font-bold text-white">
        T
      </span>
    )
  }
  return (
    <span className="inline-flex h-5 w-5 items-center justify-center rounded bg-gray-400 text-[10px] font-bold text-white">
      B
    </span>
  )
}

function BlogReviewCard({ review }: { review: BlogReview }) {
  return (
    <a
      href={review.blog_url}
      target="_blank"
      rel="noopener noreferrer"
      className="flex items-start gap-3 py-3 active:bg-gray-50"
    >
      <div className="mt-0.5 shrink-0">{sourceIcon(review.blog_source)}</div>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-gray-900">
          {review.blog_title || review.blog_url}
        </p>
        {review.blog_summary && (
          <p className="mt-0.5 line-clamp-2 text-xs text-gray-500">
            {review.blog_summary}
          </p>
        )}
      </div>
      <div className="mt-0.5 shrink-0">
        <span className="text-xs font-medium text-blue-500">보기</span>
      </div>
    </a>
  )
}

function BlogReviewSkeleton() {
  return (
    <div className="animate-pulse py-3">
      <div className="flex items-start gap-3">
        <div className="h-5 w-5 rounded bg-gray-200" />
        <div className="flex-1 space-y-1.5">
          <div className="h-4 w-3/4 rounded bg-gray-200" />
          <div className="h-3 w-full rounded bg-gray-100" />
        </div>
      </div>
    </div>
  )
}

interface BlogReviewSectionProps {
  academyId: string
}

export default function BlogReviewSection({
  academyId,
}: BlogReviewSectionProps) {
  const [showSubmit, setShowSubmit] = useState(false)
  const [showLogin, setShowLogin] = useState(false)
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)

  const { data, isLoading, isError } = useQuery({
    queryKey: ['blogReviews', academyId],
    queryFn: () => getBlogReviews(academyId),
    enabled: !!academyId,
    staleTime: 30_000,
  })

  const reviews = data?.data?.items ?? []

  const handleSubmitClick = () => {
    if (!isAuthenticated) {
      setShowLogin(true)
      return
    }
    setShowSubmit(true)
  }

  return (
    <section className="px-4 py-5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <svg className="h-5 w-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 21a9.004 9.004 0 008.716-6.747M12 21a9.004 9.004 0 01-8.716-6.747M12 21c2.485 0 4.5-4.03 4.5-9S14.485 3 12 3m0 18c-2.485 0-4.5-4.03-4.5-9S9.515 3 12 3m0 0a8.997 8.997 0 017.843 4.582M12 3a8.997 8.997 0 00-7.843 4.582m15.686 0A11.953 11.953 0 0112 10.5c-2.998 0-5.74-1.1-7.843-2.918m15.686 0A8.959 8.959 0 0121 12c0 .778-.099 1.533-.284 2.253m0 0A17.919 17.919 0 0112 16.5c-3.162 0-6.133-.815-8.716-2.247m0 0A9.015 9.015 0 013 12c0-1.605.42-3.113 1.157-4.418" />
          </svg>
          <h2 className="text-base font-bold text-gray-900">
            블로그 후기{' '}
            <span className="text-gray-400">{reviews.length}</span>
          </h2>
        </div>
        <button
          type="button"
          onClick={handleSubmitClick}
          className="text-sm font-medium text-blue-500 active:text-blue-600"
        >
          후기 등록
        </button>
      </div>

      {isLoading && (
        <div className="divide-y divide-gray-100">
          <BlogReviewSkeleton />
          <BlogReviewSkeleton />
        </div>
      )}

      {isError && (
        <div className="mt-4 py-4 text-center">
          <p className="text-sm text-gray-400">
            블로그 후기를 불러오지 못했습니다.
          </p>
        </div>
      )}

      {!isLoading && !isError && reviews.length === 0 && (
        <div className="mt-4 py-4 text-center">
          <p className="text-sm text-gray-400">
            등록된 블로그 후기가 없습니다
          </p>
        </div>
      )}

      {!isLoading && !isError && reviews.length > 0 && (
        <div className="divide-y divide-gray-100">
          {reviews.map((review) => (
            <BlogReviewCard key={review.id} review={review} />
          ))}
        </div>
      )}

      <BlogReviewSubmitSheet
        open={showSubmit}
        onClose={() => setShowSubmit(false)}
        academyId={academyId}
      />

      <LoginPromptSheet
        open={showLogin}
        onClose={() => setShowLogin(false)}
      />
    </section>
  )
}
