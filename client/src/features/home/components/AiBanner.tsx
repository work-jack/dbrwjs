import { useNavigate } from 'react-router-dom'

export default function AiBanner() {
  const navigate = useNavigate()

  return (
    <button
      type="button"
      onClick={() => navigate('/ai')}
      className="mx-4 flex w-[calc(100%-2rem)] items-center gap-4 rounded-2xl bg-gradient-to-r from-blue-500 to-indigo-500 p-5 text-left shadow-md transition-transform active:scale-[0.98]"
    >
      <div className="flex-1">
        <p className="text-lg font-bold leading-snug text-white">
          AI에게 우리 아이 맞춤 교육 추천받기
        </p>
        <p className="mt-1 text-sm leading-snug text-blue-100">
          고민을 입력하면 맞춤 카테고리를 추천해드려요
        </p>
      </div>

      {/* Sparkle / AI icon */}
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-white/20">
        <svg
          className="h-7 w-7 text-white"
          fill="currentColor"
          viewBox="0 0 24 24"
        >
          <path d="M12 2l2.09 6.26L20.18 10l-6.09 1.74L12 18l-2.09-6.26L3.82 10l6.09-1.74L12 2zM19 15l1.04 3.13L23.18 19l-3.14.87L19 23l-1.04-3.13L14.82 19l3.14-.87L19 15z" />
        </svg>
      </div>
    </button>
  )
}
