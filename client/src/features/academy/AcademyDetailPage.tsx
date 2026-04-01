import { useParams, useNavigate } from 'react-router-dom'
import { useAcademyDetail } from './hooks/useAcademyDetail'
import ImageCarousel from './components/ImageCarousel'
import AcademyHeader from './components/AcademyHeader'
import ActionButtons from './components/ActionButtons'
import MiniMap from './components/MiniMap'
import CostInfo from './components/CostInfo'
import OperationInfo from './components/OperationInfo'
import ReviewSection from './components/ReviewSection'
import BlogReviewSection from './components/BlogReviewSection'
import OwnerClaimBanner from './components/OwnerClaimBanner'

function DetailSkeleton() {
  return (
    <div className="animate-pulse">
      <div className="h-[200px] w-full bg-gray-200" />
      <div className="px-4 pt-4">
        <div className="h-6 w-3/4 rounded bg-gray-200" />
        <div className="mt-3 h-4 w-1/3 rounded bg-gray-100" />
        <div className="mt-3 flex gap-2">
          <div className="h-6 w-14 rounded-full bg-gray-100" />
          <div className="h-6 w-12 rounded-full bg-gray-100" />
        </div>
      </div>
      <div className="mt-4 flex gap-2 px-4">
        <div className="h-12 flex-1 rounded-xl bg-gray-100" />
        <div className="h-12 flex-1 rounded-xl bg-gray-100" />
        <div className="h-12 flex-1 rounded-xl bg-gray-100" />
      </div>
      <div className="mt-6 px-4">
        <div className="h-[160px] w-full rounded-xl bg-gray-100" />
      </div>
      <div className="mt-6 space-y-3 px-4">
        <div className="h-5 w-1/4 rounded bg-gray-200" />
        <div className="rounded-xl bg-gray-50 p-4">
          <div className="h-4 w-2/3 rounded bg-gray-100" />
          <div className="mt-2 h-4 w-1/2 rounded bg-gray-100" />
        </div>
      </div>
    </div>
  )
}

export default function AcademyDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { academy, isLoading, error, refetch } = useAcademyDetail(id ?? '')

  const handleWriteReview = () => {
    navigate(`/academy/${id}/review`)
  }

  return (
    <div className="flex min-h-dvh flex-col bg-gray-50">
      {/* Back button */}
      <div className="sticky top-0 z-10 border-b border-gray-100 bg-white/90 backdrop-blur-sm">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="flex min-h-[48px] items-center gap-1 px-3"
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
          <span className="text-sm font-medium text-gray-700">뒤로</span>
        </button>
      </div>

      {/* Loading */}
      {isLoading && <DetailSkeleton />}

      {/* Error */}
      {error && !isLoading && (
        <div className="flex flex-1 flex-col items-center justify-center px-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-red-50">
            <svg className="h-8 w-8 text-red-300" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
            </svg>
          </div>
          <p className="mt-3 text-sm text-gray-500">
            정보를 불러오는 데 실패했습니다
          </p>
          <button
            type="button"
            onClick={() => refetch()}
            className="mt-4 rounded-xl bg-blue-500 px-6 py-2.5 text-sm font-semibold text-white shadow-sm active:bg-blue-600"
          >
            다시 시도
          </button>
        </div>
      )}

      {/* Content */}
      {academy && !isLoading && (
        <div>
          <ImageCarousel images={academy.images} />

          <div className="bg-white">
            <AcademyHeader academy={academy} />
            <ActionButtons academy={academy} />
          </div>

          <div className="mt-2 bg-white">
            <MiniMap
              lat={academy.lat}
              lng={academy.lng}
              name={academy.name}
              address={academy.address}
            />
          </div>

          <div className="mt-2 bg-white">
            <CostInfo academy={academy} />
          </div>

          <div className="mt-2 bg-white">
            <OperationInfo academy={academy} />
          </div>

          <div className="mt-2 bg-white">
            <ReviewSection
              academyId={academy.id}
              reviewCount={academy.review_count}
              onWriteReview={handleWriteReview}
            />
          </div>

          <div className="mt-2 bg-white">
            <BlogReviewSection academyId={academy.id} />
          </div>

          {/* 원장 등록 배너 */}
          <div className="mt-2 bg-white">
            <OwnerClaimBanner academyId={academy.id} academyName={academy.name} />
          </div>
        </div>
      )}

    </div>
  )
}
