import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import StarRating from '@/shared/components/StarRating'
import { getReviewComments, addReviewComment, deleteReviewComment } from '@/api/reviews'
import { useAuthStore } from '@/stores/authStore'
import type { Review } from '@/types/review'

interface ReviewItemProps {
  review: Review
}

function maskName(name: string): string {
  if (name.length <= 1) return '*'
  return name[0] + '*'.repeat(name.length - 1)
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}.${m}.${day}`
}

function childAgeLabel(age?: number | null, grade?: string | null): string | null {
  if (!grade && age == null) return null
  const parts: string[] = []
  if (grade) parts.push(grade)
  if (age != null) parts.push(`(${age}세)`)
  return parts.join(' ')
}

export default function ReviewItem({ review }: ReviewItemProps) {
  const [showComments, setShowComments] = useState(false)
  const [commentText, setCommentText] = useState('')
  const queryClient = useQueryClient()
  const user = useAuthStore((s) => s.user)
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)

  const { data: commentsData, isLoading: commentsLoading } = useQuery({
    queryKey: ['reviewComments', review.id],
    queryFn: () => getReviewComments(review.id),
    enabled: showComments,
    staleTime: 30_000,
  })

  const comments = commentsData?.data ?? []

  const addCommentMutation = useMutation({
    mutationFn: (content: string) => addReviewComment(review.id, content),
    onSuccess: () => {
      setCommentText('')
      queryClient.invalidateQueries({ queryKey: ['reviewComments', review.id] })
      queryClient.invalidateQueries({ queryKey: ['academyReviews'] })
    },
  })

  const deleteCommentMutation = useMutation({
    mutationFn: (commentId: string) => deleteReviewComment(commentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reviewComments', review.id] })
      queryClient.invalidateQueries({ queryKey: ['academyReviews'] })
    },
  })

  const handleAddComment = () => {
    const trimmed = commentText.trim()
    if (!trimmed) return
    addCommentMutation.mutate(trimmed)
  }

  const ageTag = childAgeLabel(review.child_age, review.child_grade)
  const commentCount = review.comment_count ?? 0

  return (
    <div className="py-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-700">
            {maskName(review.user_nickname)}
          </span>
          {ageTag && (
            <span className="rounded-full bg-blue-50 px-2 py-0.5 text-[11px] font-medium text-blue-600">
              {ageTag}
            </span>
          )}
          <span className="text-xs text-gray-300">
            {formatDate(review.created_at)}
          </span>
        </div>
        <StarRating rating={review.rating} size="sm" />
      </div>
      <p className="mt-2 text-sm leading-relaxed text-gray-600">
        {review.content}
      </p>
      {review.photos.length > 0 && (
        <div className="no-scrollbar mt-2 flex gap-2 overflow-x-auto">
          {review.photos.map((src, i) => (
            <img
              key={i}
              src={src}
              alt={`리뷰 사진 ${i + 1}`}
              className="h-16 w-16 shrink-0 rounded-lg object-cover"
            />
          ))}
        </div>
      )}

      {/* 댓글 토글 버튼 */}
      <button
        type="button"
        onClick={() => setShowComments(!showComments)}
        className="mt-2 flex min-h-[34px] items-center gap-1 text-xs font-medium text-gray-400 active:text-gray-600"
      >
        <svg className="h-3.5 w-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 20.25c4.97 0 9-3.694 9-8.25s-4.03-8.25-9-8.25S3 7.444 3 12c0 2.104.859 4.023 2.273 5.48.432.447.74 1.04.586 1.641a4.483 4.483 0 01-.923 1.785A5.969 5.969 0 006 21c1.282 0 2.47-.402 3.445-1.087.81.22 1.668.337 2.555.337z" />
        </svg>
        댓글 {commentCount > 0 ? `${commentCount}개` : ''}
        <svg
          className={`h-3 w-3 transition-transform ${showComments ? 'rotate-180' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          strokeWidth={2}
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
        </svg>
      </button>

      {/* 댓글 섹션 (펼침) */}
      {showComments && (
        <div className="mt-2 rounded-lg bg-gray-50 px-3 py-2">
          {commentsLoading && (
            <p className="py-2 text-center text-xs text-gray-400">불러오는 중...</p>
          )}
          {!commentsLoading && comments.length === 0 && (
            <p className="py-2 text-center text-xs text-gray-400">아직 댓글이 없습니다</p>
          )}
          {comments.map((comment) => (
            <div key={comment.id} className="flex items-start justify-between border-b border-gray-100 py-2 last:border-0">
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-1.5">
                  <span className="text-xs font-medium text-gray-600">
                    {maskName(comment.user_nickname)}
                  </span>
                  <span className="text-[10px] text-gray-300">
                    {formatDate(comment.created_at)}
                  </span>
                </div>
                <p className="mt-0.5 text-xs leading-relaxed text-gray-600">
                  {comment.content}
                </p>
              </div>
              {user?.id === comment.user_id && (
                <button
                  type="button"
                  onClick={() => deleteCommentMutation.mutate(comment.id)}
                  disabled={deleteCommentMutation.isPending}
                  className="ml-2 shrink-0 text-[10px] text-red-400 active:text-red-600"
                >
                  삭제
                </button>
              )}
            </div>
          ))}

          {/* 댓글 작성 */}
          {isAuthenticated ? (
            <div className="mt-2 flex gap-2">
              <input
                type="text"
                value={commentText}
                onChange={(e) => setCommentText(e.target.value)}
                placeholder="댓글 작성..."
                className="min-h-[34px] min-w-0 flex-1 rounded-lg border border-gray-200 bg-white px-3 text-xs text-gray-900 placeholder:text-gray-400 focus:border-blue-400 focus:outline-none"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.nativeEvent.isComposing) {
                    handleAddComment()
                  }
                }}
              />
              <button
                type="button"
                onClick={handleAddComment}
                disabled={addCommentMutation.isPending || !commentText.trim()}
                className="flex min-h-[34px] shrink-0 items-center rounded-lg bg-blue-500 px-3 text-xs font-medium text-white disabled:bg-gray-300 active:bg-blue-600"
              >
                등록
              </button>
            </div>
          ) : (
            <p className="mt-2 text-center text-[11px] text-gray-400">
              로그인 후 댓글을 작성할 수 있습니다
            </p>
          )}
        </div>
      )}
    </div>
  )
}
