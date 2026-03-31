import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useAuthStore } from '@/stores/authStore'
import { getMyReviews, getMySavedAcademies, getMyChildren } from '@/api/users'
import { deleteReview } from '@/api/reviews'
import { logout as logoutApi, withdraw as withdrawApi } from '@/api/auth'
import StarRating from '@/shared/components/StarRating'
import Spinner from '@/shared/components/Spinner'
import { showToast } from '@/shared/components/Toast'
import { getAutoGrade } from '@/shared/utils/childAge'

function formatDate(dateStr: string): string {
  const d = new Date(dateStr)
  return `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`
}

const PROVIDER_LABEL: Record<string, string> = {
  kakao: '카카오',
  naver: '네이버',
}

export default function MyPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const user = useAuthStore((s) => s.user)
  const storeLogout = useAuthStore((s) => s.logout)
  const [showWithdrawConfirm, setShowWithdrawConfirm] = useState(false)
  const [deleteTargetId, setDeleteTargetId] = useState<string | null>(null)

  const { data: reviewsData, isLoading: reviewsLoading } = useQuery({
    queryKey: ['myReviews'],
    queryFn: () => getMyReviews(1),
  })

  const { data: savedData, isLoading: savedLoading } = useQuery({
    queryKey: ['mySavedAcademies'],
    queryFn: () => getMySavedAcademies(1),
    staleTime: 0, // 항상 최신 데이터 (북마크 토글 반영)
  })

  const logoutMutation = useMutation({
    mutationFn: logoutApi,
    onSuccess: () => {
      storeLogout()
      queryClient.clear()
      navigate('/', { replace: true })
    },
    onError: () => {
      // Even if API fails, log out locally
      storeLogout()
      queryClient.clear()
      navigate('/', { replace: true })
    },
  })

  const withdrawMutation = useMutation({
    mutationFn: withdrawApi,
    onSuccess: () => {
      storeLogout()
      queryClient.clear()
      showToast('회원탈퇴가 완료되었습니다', 'success')
      navigate('/', { replace: true })
    },
    onError: () => {
      showToast('회원탈퇴에 실패했습니다', 'error')
    },
  })

  const deleteReviewMutation = useMutation({
    mutationFn: (reviewId: string) => deleteReview(reviewId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['myReviews'] })
      queryClient.invalidateQueries({ queryKey: ['academyReviews'] })
      queryClient.invalidateQueries({ queryKey: ['academyDetail'] })
      showToast('리뷰가 삭제되었습니다', 'success')
    },
    onError: () => {
      showToast('리뷰 삭제에 실패했습니다', 'error')
    },
  })

  const reviews = reviewsData?.data?.items ?? []
  const savedAcademies = savedData?.data?.items ?? []
  const { data: childrenData } = useQuery({
    queryKey: ['myChildren'],
    queryFn: getMyChildren,
    staleTime: 0,
  })
  const rawChildren = childrenData?.data
  const childrenList = Array.isArray(rawChildren) ? rawChildren : (rawChildren as any)?.items ?? []

  return (
    <div className="flex min-h-dvh flex-col pb-20">
      {/* Header */}
      <div className="border-b border-gray-100 bg-white px-4 pt-6 pb-4">
        <h1 className="text-lg font-bold text-gray-900">마이페이지</h1>
      </div>

      {/* Profile Section */}
      <section className="border-b border-gray-100 px-4 py-5">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-100 text-xl">
            👤
          </div>
          <div>
            <p className="text-base font-semibold text-gray-900">
              {user?.nickname ?? '사용자'}
            </p>
            <p className="text-xs text-gray-400">
              {PROVIDER_LABEL[user?.oauth_provider ?? ''] ?? ''} 로그인
            </p>
          </div>
        </div>
      </section>

      {/* Children Info */}
      <section className="border-b border-gray-100">
        <Link
          to="/my/child"
          className="flex min-h-[52px] items-center justify-between px-4 py-3 active:bg-gray-50"
        >
          <div className="flex-1">
            <p className="text-sm font-medium text-gray-900">
              자녀 정보 설정
            </p>
            {childrenList.length > 0 ? (
              <div className="mt-2 flex flex-col gap-1.5">
                {childrenList.map((c: any, i: number) => {
                  const age = new Date().getFullYear() - c.birth_year
                  const autoGrade = getAutoGrade(c.birth_year)
                  return (
                    <div key={c.id ?? i} className="flex items-center gap-2 rounded-lg bg-gray-50 px-3 py-1.5">
                      <span className="text-sm">👶</span>
                      <span className="text-xs font-medium text-gray-700">
                        {c.nickname || `자녀 ${i + 1}`}
                      </span>
                      <span className="rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-600">
                        {age}세
                      </span>
                      <span className="rounded-full bg-blue-50 px-2 py-0.5 text-xs text-blue-600">
                        {autoGrade}
                      </span>
                    </div>
                  )
                })}
              </div>
            ) : (
              <p className="mt-1 text-xs text-gray-400">
                자녀 정보를 등록해주세요
              </p>
            )}
          </div>
          <svg
            className="h-5 w-5 text-gray-400"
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
        </Link>
      </section>

      {/* My Reviews */}
      <section className="border-b border-gray-100 px-4 py-5">
        <h2 className="text-sm font-bold text-gray-900">
          내가 쓴 리뷰{' '}
          <span className="text-gray-400">
            {reviewsData?.data?.pagination.total_count ?? 0}
          </span>
        </h2>

        {reviewsLoading && (
          <div className="flex justify-center py-6">
            <Spinner className="h-6 w-6" />
          </div>
        )}

        {!reviewsLoading && reviews.length === 0 && (
          <p className="mt-4 text-center text-sm text-gray-400">
            작성한 리뷰가 없습니다
          </p>
        )}

        {!reviewsLoading && reviews.length > 0 && (
          <div className="mt-3 flex flex-col gap-3">
            {reviews.map((review) => (
              <div
                key={review.id}
                className="rounded-xl border border-gray-100 bg-white p-3"
              >
                <div className="flex items-center justify-between">
                  <Link
                    to={`/academy/${review.academy?.id ?? review.academy_id}`}
                    className="text-xs font-medium text-blue-500"
                  >
                    {review.academy?.name ?? review.academy_name ?? '교육기관'}
                  </Link>
                  <StarRating rating={review.rating} size="sm" />
                </div>
                <p className="mt-1.5 line-clamp-2 text-sm text-gray-600">
                  {review.content}
                </p>
                <div className="mt-2 flex items-center justify-between">
                  <span className="text-xs text-gray-400">
                    {formatDate(review.created_at)}
                  </span>
                  <div className="flex gap-1.5">
                    <button
                      type="button"
                      onClick={() =>
                        navigate(
                          `/academy/${review.academy?.id ?? review.academy_id}/review?edit=${review.id}`
                        )
                      }
                      className="min-h-[32px] rounded-lg border border-gray-200 px-3 text-xs font-medium text-gray-600 active:bg-gray-50"
                    >
                      수정
                    </button>
                    <button
                      type="button"
                      onClick={() => setDeleteTargetId(review.id)}
                      className="min-h-[32px] rounded-lg border border-red-200 px-3 text-xs font-medium text-red-500 active:bg-red-50"
                    >
                      삭제
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Saved Academies */}
      <section className="border-b border-gray-100 px-4 py-5">
        <h2 className="text-sm font-bold text-gray-900">
          저장한 교육기관{' '}
          <span className="text-gray-400">
            {savedData?.data?.pagination.total_count ?? 0}
          </span>
        </h2>

        {savedLoading && (
          <div className="flex justify-center py-6">
            <Spinner className="h-6 w-6" />
          </div>
        )}

        {!savedLoading && savedAcademies.length === 0 && (
          <p className="mt-4 text-center text-sm text-gray-400">
            저장한 교육기관이 없습니다
          </p>
        )}

        {!savedLoading && savedAcademies.length > 0 && (
          <div className="mt-3 flex flex-col gap-2">
            {savedAcademies.map((academy) => (
              <Link
                key={academy.id}
                to={`/academy/${academy.id}`}
                className="flex min-h-[44px] items-center justify-between rounded-xl border border-gray-100 px-3 py-2 active:bg-gray-50"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">
                    {academy.name}
                  </p>
                  <p className="text-xs text-gray-400">
                    {academy.categories.map((c) => c.name).join(', ')}
                  </p>
                </div>
                <StarRating
                  rating={academy.rating_avg}
                  size="sm"
                  count={academy.review_count}
                />
              </Link>
            ))}
          </div>
        )}
      </section>

      {/* 문의 */}
      <section className="border-b border-gray-100">
        <a
          href="http://pf.kakao.com/_uKdMX/chat"
          target="_blank"
          rel="noopener noreferrer"
          className="flex min-h-[52px] items-center justify-between px-4 active:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-yellow-100">
              <svg className="h-4 w-4 text-yellow-600" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 3C6.48 3 2 6.36 2 10.44c0 2.62 1.75 4.93 4.38 6.24l-1.12 4.1a.3.3 0 00.46.33l4.78-3.18c.49.06.99.1 1.5.1 5.52 0 10-3.36 10-7.59C22 6.36 17.52 3 12 3z" />
              </svg>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">광고/제휴 문의</p>
              <p className="text-xs text-gray-400">카카오톡 채널로 문의하기</p>
            </div>
          </div>
          <svg className="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
          </svg>
        </a>
        <a
          href="http://pf.kakao.com/_uKdMX/chat"
          target="_blank"
          rel="noopener noreferrer"
          className="flex min-h-[52px] items-center justify-between px-4 active:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-100">
              <svg className="h-4 w-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z" />
              </svg>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">고객센터</p>
              <p className="text-xs text-gray-400">카카오톡 채널로 문의하기</p>
            </div>
          </div>
          <svg className="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
          </svg>
        </a>
      </section>

      {/* Actions */}
      <section className="px-4 py-5">
        <button
          type="button"
          onClick={() => logoutMutation.mutate()}
          disabled={logoutMutation.isPending}
          className="flex min-h-[44px] w-full items-center justify-center rounded-xl border border-gray-200 text-sm font-medium text-gray-700 active:bg-gray-50"
        >
          {logoutMutation.isPending ? '로그아웃 중...' : '로그아웃'}
        </button>

        <button
          type="button"
          onClick={() => setShowWithdrawConfirm(true)}
          className="mt-3 flex min-h-[44px] w-full items-center justify-center text-sm text-gray-400 underline underline-offset-2"
        >
          회원탈퇴
        </button>
      </section>

      {/* Review Delete Confirm Dialog */}
      {deleteTargetId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-6">
          <div className="w-full max-w-[320px] rounded-2xl bg-white p-6">
            <h3 className="text-base font-bold text-gray-900">
              리뷰 삭제
            </h3>
            <p className="mt-2 text-sm text-gray-600">
              이 리뷰를 삭제하시겠습니까? 삭제된 리뷰는 복구할 수 없습니다.
            </p>
            <div className="mt-5 flex gap-2">
              <button
                type="button"
                onClick={() => setDeleteTargetId(null)}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
              >
                취소
              </button>
              <button
                type="button"
                onClick={() => {
                  deleteReviewMutation.mutate(deleteTargetId)
                  setDeleteTargetId(null)
                }}
                disabled={deleteReviewMutation.isPending}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl bg-red-500 text-sm font-semibold text-white active:bg-red-600"
              >
                삭제
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Withdraw Confirm Dialog */}
      {showWithdrawConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-6">
          <div className="w-full max-w-[320px] rounded-2xl bg-white p-6">
            <h3 className="text-base font-bold text-gray-900">
              회원탈퇴
            </h3>
            <p className="mt-2 text-sm text-gray-600">
              정말 탈퇴하시겠습니까? 모든 데이터가 삭제되며 복구할 수
              없습니다.
            </p>
            <div className="mt-5 flex gap-2">
              <button
                type="button"
                onClick={() => setShowWithdrawConfirm(false)}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
              >
                취소
              </button>
              <button
                type="button"
                onClick={() => {
                  setShowWithdrawConfirm(false)
                  withdrawMutation.mutate()
                }}
                disabled={withdrawMutation.isPending}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl bg-red-500 text-sm font-semibold text-white active:bg-red-600"
              >
                탈퇴하기
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
