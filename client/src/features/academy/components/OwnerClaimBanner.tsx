import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useAuthStore } from '@/stores/authStore'
import { getClaimStatus } from '@/api/owner'
import OwnerClaimSheet from './OwnerClaimSheet'

interface OwnerClaimBannerProps {
  academyId: string
  academyName: string
}

export default function OwnerClaimBanner({
  academyId,
  academyName,
}: OwnerClaimBannerProps) {
  const [sheetOpen, setSheetOpen] = useState(false)
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  const navigate = useNavigate()

  // 로그인 상태에서만 인증 상태 확인
  const { data: claimData } = useQuery({
    queryKey: ['ownerClaimStatus', academyId],
    queryFn: getClaimStatus,
    enabled: isAuthenticated,
    staleTime: 60_000,
  })

  // 인증 완료된 학원이면 배너 숨김
  const claims = claimData?.data
  const isVerified = Array.isArray(claims)
    ? claims.some((c: any) => c.academy_id === academyId && c.verified)
    : (claims as any)?.academy_id === academyId && (claims as any)?.verified

  // 인증 대기 중
  const isPending = Array.isArray(claims)
    ? claims.some((c: any) => c.academy_id === academyId && !c.verified)
    : (claims as any)?.academy_id === academyId && !(claims as any)?.verified

  if (isVerified) {
    return (
      <div className="px-4 py-3">
        <div className="flex items-center gap-2 rounded-lg bg-green-50 px-3 py-2">
          <svg className="h-4 w-4 text-green-600" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.857-9.809a.75.75 0 00-1.214-.882l-3.483 4.79-1.88-1.88a.75.75 0 10-1.06 1.061l2.5 2.5a.75.75 0 001.137-.089l4-5.5z" clipRule="evenodd" />
          </svg>
          <span className="text-xs font-medium text-green-700">인증된 학원</span>
        </div>
      </div>
    )
  }

  if (isPending) {
    return (
      <div className="px-4 py-3">
        <div className="flex items-center gap-2 rounded-lg bg-amber-50 px-3 py-2">
          <svg className="h-4 w-4 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="text-xs font-medium text-amber-700">원장 인증 심사 중</span>
        </div>
      </div>
    )
  }

  const handleClick = () => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setSheetOpen(true)
  }

  return (
    <>
      <div className="px-4 py-5">
        <div className="rounded-xl border border-blue-100 bg-blue-50 p-4">
          <div className="flex items-start gap-3">
            <div className="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-full bg-blue-100">
              <svg
                className="h-5 w-5 text-blue-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                strokeWidth={1.5}
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z"
                />
              </svg>
            </div>
            <div className="flex-1">
              <p className="text-sm font-semibold text-gray-900">
                이 학원의 원장이신가요?
              </p>
              <p className="mt-0.5 text-xs text-gray-500">
                무료로 학원 정보를 직접 등록하고 관리하세요
              </p>
              <button
                type="button"
                onClick={handleClick}
                className="mt-3 rounded-lg bg-blue-500 px-4 py-2 text-sm font-semibold text-white active:bg-blue-600"
              >
                원장 인증 신청
              </button>
            </div>
          </div>
        </div>
      </div>

      <OwnerClaimSheet
        open={sheetOpen}
        onClose={() => setSheetOpen(false)}
        academyId={academyId}
        academyName={academyName}
      />
    </>
  )
}
