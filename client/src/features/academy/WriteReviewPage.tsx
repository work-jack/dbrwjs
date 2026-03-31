import { useState, useEffect, useMemo } from 'react'
import {
  useParams,
  useNavigate,
  useSearchParams,
} from 'react-router-dom'
import { useMutation, useQuery } from '@tanstack/react-query'
import { useAcademyDetail } from './hooks/useAcademyDetail'
import { createReview, updateReview } from '@/api/reviews'
import { getMyReviews } from '@/api/users'
import { useChildStore } from '@/stores/childStore'
import StarRatingInput from './components/StarRatingInput'
import Spinner from '@/shared/components/Spinner'
import { showToast } from '@/shared/components/Toast'

const MIN_LENGTH = 20
const MAX_LENGTH = 1000
const CURRENT_YEAR = new Date().getFullYear()

export default function WriteReviewPage() {
  const { id: academyId } = useParams<{ id: string }>()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const editReviewId = searchParams.get('edit')
  const isEditMode = !!editReviewId

  const { academy } = useAcademyDetail(academyId ?? '')

  const [rating, setRating] = useState(0)
  const [content, setContent] = useState('')
  const [prefilled, setPrefilled] = useState(false)

  // 자녀 정보 자동 반영
  const children = useChildStore((s) => s.children)
  const firstChild = children.length > 0 ? children[0] : null
  const defaultChildAge = firstChild ? CURRENT_YEAR - firstChild.birth_year : null
  const defaultChildGrade = firstChild?.grade || null

  const [childAge, setChildAge] = useState<number | null>(defaultChildAge)
  const [childGrade, setChildGrade] = useState<string | null>(defaultChildGrade)
  const [showChildTag, setShowChildTag] = useState(!!firstChild)

  // 자녀 정보가 로드된 후 초기값 세팅
  useEffect(() => {
    if (firstChild && !prefilled) {
      setChildAge(CURRENT_YEAR - firstChild.birth_year)
      setChildGrade(firstChild.grade || null)
      setShowChildTag(true)
    }
  }, [firstChild, prefilled])

  const childTagLabel = useMemo(() => {
    const parts: string[] = []
    if (childGrade) parts.push(`${childGrade}`)
    if (childAge != null) parts.push(`${childAge}세`)
    if (parts.length === 0) return null
    return `${parts.join(' ')} 자녀`
  }, [childAge, childGrade])

  // Fetch existing review data for edit mode
  const { data: myReviewsData } = useQuery({
    queryKey: ['myReviews'],
    queryFn: () => getMyReviews(1),
    enabled: isEditMode,
  })

  // Prefill data in edit mode
  useEffect(() => {
    if (isEditMode && myReviewsData && !prefilled) {
      const existing = myReviewsData.data?.items.find(
        (r) => r.id === editReviewId
      )
      if (existing) {
        setRating(existing.rating)
        setContent(existing.content)
        setPrefilled(true)
      }
    }
  }, [isEditMode, myReviewsData, editReviewId, prefilled])

  const createMutation = useMutation({
    mutationFn: () =>
      createReview(academyId!, {
        rating,
        content,
        child_age: showChildTag ? childAge : null,
        child_grade: showChildTag ? childGrade : null,
      }),
    onSuccess: () => {
      showToast('리뷰가 등록되었습니다', 'success')
      navigate(`/academy/${academyId}`, { replace: true })
    },
    onError: () => {
      showToast('리뷰 등록에 실패했습니다', 'error')
    },
  })

  const updateMutation = useMutation({
    mutationFn: () =>
      updateReview(editReviewId!, {
        rating,
        content,
        child_age: showChildTag ? childAge : null,
        child_grade: showChildTag ? childGrade : null,
      }),
    onSuccess: () => {
      showToast('리뷰가 수정되었습니다', 'success')
      navigate(-1)
    },
    onError: () => {
      showToast('리뷰 수정에 실패했습니다', 'error')
    },
  })

  const isSubmitting = createMutation.isPending || updateMutation.isPending
  const isValid = rating > 0 && content.length >= MIN_LENGTH

  const handleSubmit = () => {
    if (!isValid || isSubmitting) return
    if (isEditMode) {
      updateMutation.mutate()
    } else {
      createMutation.mutate()
    }
  }

  return (
    <div className="flex min-h-dvh flex-col pb-24">
      {/* Header */}
      <div className="sticky top-0 z-10 flex min-h-[48px] items-center border-b border-gray-100 bg-white px-4">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="flex min-h-[44px] items-center gap-1"
        >
          <svg
            className="h-5 w-5 text-gray-700"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            strokeWidth={2}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M15.75 19.5L8.25 12l7.5-7.5"
            />
          </svg>
          <span className="text-sm text-gray-700">뒤로</span>
        </button>
        <h1 className="flex-1 text-center text-base font-bold text-gray-900 pr-10">
          {isEditMode ? '리뷰 수정' : '리뷰 작성'}
        </h1>
      </div>

      <div className="flex-1 px-4 pt-6">
        {/* Academy Name */}
        <div className="text-center">
          <p className="text-base font-semibold text-gray-900">
            {academy?.name ?? '교육기관'}
          </p>
        </div>

        {/* Star Rating */}
        <div className="mt-6 flex flex-col items-center gap-2">
          <p className="text-sm text-gray-500">별점을 선택해주세요</p>
          <StarRatingInput value={rating} onChange={setRating} />
          {rating > 0 && (
            <p className="text-sm font-medium text-amber-500">
              {rating}점
            </p>
          )}
        </div>

        {/* 자녀 연령 태그 */}
        {!isEditMode && childTagLabel && showChildTag && (
          <div className="mt-4 flex items-center justify-center gap-2">
            <span className="inline-flex items-center gap-1 rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-600">
              {childTagLabel}
              <button
                type="button"
                onClick={() => setShowChildTag(false)}
                className="ml-0.5 flex h-4 w-4 items-center justify-center rounded-full text-blue-400 hover:bg-blue-100 hover:text-blue-600"
              >
                <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </span>
          </div>
        )}

        {/* Text Area */}
        <div className="mt-8">
          <textarea
            value={content}
            onChange={(e) => {
              if (e.target.value.length <= MAX_LENGTH) {
                setContent(e.target.value)
              }
            }}
            placeholder="솔직한 리뷰를 작성해주세요 (최소 20자)"
            className="h-40 w-full resize-none rounded-xl border border-gray-200 px-4 py-3 text-sm leading-relaxed text-gray-900 placeholder:text-gray-400 focus:border-blue-400 focus:outline-none focus:ring-1 focus:ring-blue-400"
          />
          <div className="mt-1 flex justify-end">
            <span
              className={`text-xs ${
                content.length < MIN_LENGTH
                  ? 'text-gray-400'
                  : 'text-green-500'
              }`}
            >
              {content.length}/{MIN_LENGTH}자
            </span>
          </div>
        </div>

        {/* Warning */}
        <p className="mt-4 text-center text-xs text-gray-400">
          허위/광고성 리뷰는 통보 없이 삭제될 수 있습니다
        </p>
      </div>

      {/* Submit Button */}
      <div className="fixed inset-x-0 bottom-0 z-10 border-t border-gray-100 bg-white px-4 pb-[env(safe-area-inset-bottom,8px)] pt-3">
        <button
          type="button"
          onClick={handleSubmit}
          disabled={!isValid || isSubmitting}
          className="flex min-h-[48px] w-full items-center justify-center rounded-xl bg-blue-500 text-base font-semibold text-white disabled:bg-gray-300 disabled:text-gray-500 active:bg-blue-600"
        >
          {isSubmitting ? (
            <Spinner className="h-5 w-5 text-white" />
          ) : isEditMode ? (
            '수정 완료'
          ) : (
            '등록'
          )}
        </button>
      </div>
    </div>
  )
}
