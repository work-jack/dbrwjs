import { useUiStore } from '@/stores/uiStore'

export default function ViewToggle() {
  const viewMode = useUiStore((s) => s.viewMode)
  const setViewMode = useUiStore((s) => s.setViewMode)

  return (
    <div className="flex overflow-hidden rounded-lg border border-gray-200">
      <button
        type="button"
        onClick={() => setViewMode('card')}
        className={`flex h-[36px] w-[36px] items-center justify-center transition-colors ${
          viewMode === 'card'
            ? 'bg-blue-500 text-white'
            : 'bg-white text-gray-500'
        }`}
        aria-label="카드 보기"
      >
        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <rect x="3" y="3" width="7" height="7" rx="1" />
          <rect x="14" y="3" width="7" height="7" rx="1" />
          <rect x="3" y="14" width="7" height="7" rx="1" />
          <rect x="14" y="14" width="7" height="7" rx="1" />
        </svg>
      </button>
      <button
        type="button"
        onClick={() => setViewMode('list')}
        className={`flex h-[36px] w-[36px] items-center justify-center transition-colors ${
          viewMode === 'list'
            ? 'bg-blue-500 text-white'
            : 'bg-white text-gray-500'
        }`}
        aria-label="리스트 보기"
      >
        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>
    </div>
  )
}
