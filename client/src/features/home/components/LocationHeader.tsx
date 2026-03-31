import { useLocationStore } from '@/stores/locationStore'
import { useGeolocation } from '@/shared/hooks/useGeolocation'

export default function LocationHeader() {
  const currentLocation = useLocationStore((s) => s.currentLocation)
  const { loading, error } = useGeolocation()

  const handleTap = () => {
    // TODO: open LocationPicker bottom sheet
    console.log('LocationPicker not yet implemented')
  }

  const locationLabel = currentLocation
    ? `${currentLocation.gu} ${currentLocation.dong}`
    : error
      ? '위치를 설정해주세요'
      : '위치 확인 중...'

  return (
    <button
      type="button"
      onClick={handleTap}
      className="flex min-h-[44px] items-center gap-1.5 px-4 py-3"
    >
      {/* Location pin icon */}
      <svg
        className="h-5 w-5 shrink-0 text-blue-500"
        fill="currentColor"
        viewBox="0 0 20 20"
      >
        <path
          fillRule="evenodd"
          d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z"
          clipRule="evenodd"
        />
      </svg>

      <span className="text-base font-semibold text-gray-900">
        {loading ? '위치 확인 중...' : locationLabel}
      </span>

      {/* Dropdown arrow */}
      <svg
        className="h-4 w-4 shrink-0 text-gray-400"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
        strokeWidth={2}
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M19 9l-7 7-7-7"
        />
      </svg>
    </button>
  )
}
