import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getPopularAcademies } from '@/api/academies'
import { useLocationStore } from '@/stores/locationStore'

const CATEGORY_STYLES: Record<string, { bg: string; text: string; emoji: string }> = {
  수학: { bg: 'bg-blue-100', text: 'text-blue-700', emoji: '📐' },
  영어: { bg: 'bg-green-100', text: 'text-green-700', emoji: '🔤' },
  미술: { bg: 'bg-pink-100', text: 'text-pink-700', emoji: '🎨' },
  음악: { bg: 'bg-purple-100', text: 'text-purple-700', emoji: '🎵' },
  체육: { bg: 'bg-orange-100', text: 'text-orange-700', emoji: '⚽' },
  코딩: { bg: 'bg-indigo-100', text: 'text-indigo-700', emoji: '💻' },
  과학: { bg: 'bg-teal-100', text: 'text-teal-700', emoji: '🔬' },
}

const DEFAULT_STYLE = { bg: 'bg-gray-100', text: 'text-gray-600', emoji: '📚' }

function getCategoryStyle(name: string) {
  return CATEGORY_STYLES[name] ?? DEFAULT_STYLE
}

function SkeletonCard() {
  return (
    <div className="w-[240px] shrink-0 animate-pulse rounded-2xl border border-gray-100 bg-white shadow-sm">
      <div className="h-[80px] rounded-t-2xl bg-gray-200" />
      <div className="p-4">
        <div className="mb-3 h-4 w-3/4 rounded bg-gray-200" />
        <div className="mb-2 flex gap-1.5">
          <div className="h-5 w-12 rounded-full bg-gray-100" />
          <div className="h-5 w-10 rounded-full bg-gray-100" />
        </div>
        <div className="mb-2 h-4 w-1/2 rounded bg-gray-100" />
        <div className="h-3 w-1/3 rounded bg-gray-100" />
      </div>
    </div>
  )
}

function StarRating({ rating }: { rating: number }) {
  return (
    <div className="flex items-center gap-1">
      <svg className="h-4 w-4 text-amber-400" fill="currentColor" viewBox="0 0 20 20">
        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
      </svg>
      <span className="text-sm font-semibold text-gray-900">
        {rating.toFixed(1)}
      </span>
    </div>
  )
}

export default function PopularAcademies() {
  const navigate = useNavigate()
  const currentLocation = useLocationStore((s) => s.currentLocation)

  const { data, isLoading } = useQuery({
    queryKey: ['popularAcademies', currentLocation?.lat, currentLocation?.lng],
    queryFn: () =>
      getPopularAcademies(currentLocation!.lat, currentLocation!.lng),
    enabled: !!currentLocation,
    staleTime: 60_000,
  })

  const raw = data?.data
  const academies = Array.isArray(raw) ? raw : (raw as any)?.items ?? []

  return (
    <section>
      <h2 className="px-4 text-lg font-bold text-gray-900">
        내 주변 인기 교육기관
      </h2>

      {!currentLocation && !isLoading && (
        <div className="mx-4 mt-3 rounded-xl bg-gray-50 px-4 py-6 text-center">
          <svg
            className="mx-auto mb-2 h-8 w-8 text-gray-300"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            strokeWidth={1.5}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M15 10.5a3 3 0 11-6 0 3 3 0 016 0z"
            />
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1115 0z"
            />
          </svg>
          <p className="text-sm text-gray-500">
            위치를 설정하면 주변 교육기관을 볼 수 있어요
          </p>
        </div>
      )}

      {isLoading && (
        <div className="no-scrollbar mt-3 flex gap-3 overflow-x-auto px-4 pb-1">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      )}

      {!isLoading && currentLocation && academies.length > 0 && (
        <div className="no-scrollbar mt-3 flex gap-3 overflow-x-auto px-4 pb-1">
          {academies.map((academy) => {
            const firstCatName =
              typeof academy.categories[0] === 'string'
                ? academy.categories[0]
                : academy.categories[0]?.name
            const style = getCategoryStyle(firstCatName ?? '')

            return (
              <button
                key={academy.id}
                type="button"
                onClick={() => navigate(`/academy/${academy.id}`)}
                className="w-[240px] shrink-0 rounded-2xl border border-gray-200 bg-white text-left shadow-sm transition-all hover:shadow-md active:scale-[0.98] active:shadow-sm"
              >
                {/* Thumbnail placeholder */}
                <div
                  className={`flex h-[72px] items-center justify-center rounded-t-2xl ${style.bg}`}
                >
                  <span className="text-3xl">{style.emoji}</span>
                </div>

                <div className="flex items-start gap-2 p-4">
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-base font-semibold text-gray-900">
                      {academy.name}
                    </p>
                    <div className="mt-2 flex flex-wrap gap-1.5">
                      {academy.categories.map((cat) => {
                        const catName = typeof cat === 'string' ? cat : cat.name
                        const catSlug = typeof cat === 'string' ? cat : cat.slug
                        const catStyle = getCategoryStyle(catName)
                        return (
                          <span
                            key={catSlug}
                            className={`rounded-full px-2 py-0.5 text-xs font-medium ${catStyle.bg} ${catStyle.text}`}
                          >
                            {catName}
                          </span>
                        )
                      })}
                    </div>
                    <div className="mt-2.5 flex items-center gap-2">
                      <StarRating rating={academy.rating_avg} />
                      <span className="text-xs text-gray-400">
                        리뷰 {academy.review_count}
                      </span>
                    </div>
                    {academy.distance_m != null && (
                      <p className="mt-1.5 text-xs text-gray-400">
                        {academy.distance_m < 1000
                          ? `${academy.distance_m}m`
                          : `${(academy.distance_m / 1000).toFixed(1)}km`}
                      </p>
                    )}
                  </div>

                  {/* Chevron to indicate tappability */}
                  <svg
                    className="mt-1 h-5 w-5 shrink-0 text-gray-300"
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
                </div>
              </button>
            )
          })}
        </div>
      )}

      {!isLoading && currentLocation && academies.length === 0 && (
        <div className="mx-4 mt-3 rounded-xl bg-gray-50 px-4 py-6 text-center">
          <p className="text-sm text-gray-500">
            주변에 등록된 교육기관이 없어요
          </p>
        </div>
      )}
    </section>
  )
}
