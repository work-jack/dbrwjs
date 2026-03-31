import { useState } from 'react'
import { useAuthStore } from '@/stores/authStore'
import { useBookmarkStore } from '@/stores/bookmarkStore'
import { showToast } from '@/shared/components/Toast'
import LoginPromptSheet from '@/features/auth/components/LoginPromptSheet'
import type { Academy } from '@/types/academy'

interface ActionButtonsProps {
  academy: Academy
}

export default function ActionButtons({ academy }: ActionButtonsProps) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  const isBookmarked = useBookmarkStore((s) => s.isBookmarked(academy.id))
  const toggleBookmark = useBookmarkStore((s) => s.toggleBookmark)
  const [loginOpen, setLoginOpen] = useState(false)

  const handleCall = () => {
    if (academy.phone) {
      window.location.href = `tel:${academy.phone}`
    } else {
      showToast('전화번호 정보가 없습니다', 'info')
    }
  }

  const handleNavigation = () => {
    const url = `https://map.kakao.com/link/to/${encodeURIComponent(academy.name)},${academy.lat},${academy.lng}`
    window.open(url, '_blank')
  }

  const handleSave = () => {
    if (!isAuthenticated) {
      setLoginOpen(true)
      return
    }
    toggleBookmark(academy.id)
    showToast(
      isBookmarked ? '저장이 해제되었습니다' : '저장되었습니다',
      'success'
    )
  }

  return (
    <>
      <div className="flex gap-2 px-4 py-4">
        <button
          type="button"
          onClick={handleCall}
          className="flex min-h-[48px] flex-1 flex-col items-center justify-center gap-1 rounded-2xl border border-gray-200 bg-white text-sm font-medium text-gray-700 shadow-sm transition-colors active:bg-gray-50"
        >
          <svg className="h-5 w-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 002.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 01-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 00-1.091-.852H4.5A2.25 2.25 0 002.25 4.5v2.25z" />
          </svg>
          <span>전화</span>
        </button>

        <button
          type="button"
          onClick={handleNavigation}
          className="flex min-h-[48px] flex-1 flex-col items-center justify-center gap-1 rounded-2xl border border-blue-200 bg-blue-50 text-sm font-medium text-blue-700 shadow-sm transition-colors active:bg-blue-100"
        >
          <svg className="h-5 w-5 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 6.75V15m6-6v8.25m.503 3.498l4.875-2.437c.381-.19.622-.58.622-1.006V4.82c0-.836-.88-1.38-1.628-1.006l-3.869 1.934c-.317.159-.69.159-1.006 0L9.503 3.252a1.125 1.125 0 00-1.006 0L3.622 5.689C3.24 5.88 3 6.27 3 6.695V19.18c0 .836.88 1.38 1.628 1.006l3.869-1.934c.317-.159.69-.159 1.006 0l4.994 2.497c.317.158.69.158 1.006 0z" />
          </svg>
          <span>길찾기</span>
        </button>

        <button
          type="button"
          onClick={handleSave}
          className={`flex min-h-[48px] flex-1 flex-col items-center justify-center gap-1 rounded-2xl border text-sm font-medium shadow-sm transition-colors active:bg-gray-50 ${
            isBookmarked
              ? 'border-amber-300 bg-amber-50 text-amber-600'
              : 'border-gray-200 bg-white text-gray-700'
          }`}
        >
          <svg
            className={`h-5 w-5 ${isBookmarked ? 'text-amber-500' : 'text-gray-400'}`}
            fill={isBookmarked ? 'currentColor' : 'none'}
            stroke="currentColor"
            viewBox="0 0 24 24"
            strokeWidth={1.5}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12z" />
          </svg>
          <span>저장</span>
        </button>
      </div>

      <LoginPromptSheet open={loginOpen} onClose={() => setLoginOpen(false)} />
    </>
  )
}
