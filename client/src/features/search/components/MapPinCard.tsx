import { useNavigate } from 'react-router-dom'
import type { AcademySummary } from '@/types/academy'

interface MapPinCardProps {
  academy: AcademySummary
  onClose: () => void
}

export default function MapPinCard({ academy, onClose }: MapPinCardProps) {
  const navigate = useNavigate()

  return (
    <div className="absolute bottom-4 left-4 right-4 z-10 rounded-xl bg-white p-3 shadow-lg">
      <button
        type="button"
        onClick={onClose}
        className="absolute right-2 top-2 flex h-[28px] w-[28px] items-center justify-center rounded-full text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        aria-label="닫기"
      >
        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>

      <button
        type="button"
        onClick={() => navigate(`/academy/${academy.id}`)}
        className="w-full text-left"
      >
        <p className="pr-6 text-sm font-bold text-gray-900">{academy.name}</p>
        <div className="mt-1 flex items-center gap-2 text-xs text-gray-500">
          {academy.categories[0] && (
            <span className="rounded bg-blue-50 px-1.5 py-0.5 text-blue-700">
              {typeof academy.categories[0] === 'string' ? academy.categories[0] : academy.categories[0].name}
            </span>
          )}
          <span className="flex items-center gap-0.5">
            <svg className="h-3 w-3 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
            </svg>
            {academy.rating_avg.toFixed(1)}
          </span>
          {academy.distance_m != null && (
            <span>
              {academy.distance_m < 1000
                ? `${academy.distance_m}m`
                : `${(academy.distance_m / 1000).toFixed(1)}km`}
            </span>
          )}
        </div>
      </button>
    </div>
  )
}
