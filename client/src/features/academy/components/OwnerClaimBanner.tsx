import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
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
