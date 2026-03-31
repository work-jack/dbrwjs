import { useEffect, useRef, useState } from 'react'
import { showToast } from '@/shared/components/Toast'

interface MiniMapProps {
  lat: number
  lng: number
  name: string
  address: string
}

declare global {
  interface Window {
    kakao?: {
      maps: {
        load: (callback: () => void) => void
        Map: new (
          container: HTMLElement,
          options: { center: unknown; level: number }
        ) => unknown
        LatLng: new (lat: number, lng: number) => unknown
        Marker: new (options: { position: unknown; map: unknown }) => unknown
      }
    }
  }
}

export default function MiniMap({ lat, lng, name, address }: MiniMapProps) {
  const mapRef = useRef<HTMLDivElement>(null)
  const [mapLoaded, setMapLoaded] = useState(false)

  useEffect(() => {
    if (!window.kakao?.maps) {
      setMapLoaded(false)
      return
    }

    window.kakao.maps.load(() => {
      if (!mapRef.current) return

      const position = new window.kakao!.maps.LatLng(lat, lng)
      const map = new window.kakao!.maps.Map(mapRef.current, {
        center: position,
        level: 4,
      })

      new window.kakao!.maps.Marker({
        position,
        map,
      })

      setMapLoaded(true)

      // Prevent map from intercepting page scroll
      const container = mapRef.current
      const preventScroll = (e: TouchEvent) => {
        if (e.touches.length === 1) {
          e.stopPropagation()
        }
      }
      container.addEventListener('touchmove', preventScroll, {
        passive: true,
      })

      return () => {
        container.removeEventListener('touchmove', preventScroll)
      }
    })
  }, [lat, lng])

  const handleCopyAddress = async () => {
    try {
      await navigator.clipboard.writeText(address)
      showToast('주소가 복사되었습니다', 'success')
    } catch {
      showToast('주소 복사에 실패했습니다', 'error')
    }
  }

  const handleOpenMap = () => {
    window.open(
      `https://map.kakao.com/link/map/${encodeURIComponent(name)},${lat},${lng}`,
      '_blank'
    )
  }

  return (
    <section className="px-4 py-4">
      <div
        ref={mapRef}
        className="h-[160px] w-full overflow-hidden rounded-xl bg-gray-100"
      >
        {!mapLoaded && (
          <div className="flex h-full items-center justify-center">
            <button
              type="button"
              onClick={handleOpenMap}
              className="text-sm text-blue-500 underline"
            >
              카카오맵에서 보기
            </button>
          </div>
        )}
      </div>
      <button
        type="button"
        onClick={handleCopyAddress}
        className="mt-2 flex w-full items-center gap-1.5 text-left"
      >
        <svg
          className="h-4 w-4 shrink-0 text-gray-400"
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
        <span className="text-sm text-gray-600">{address}</span>
        <svg
          className="h-3.5 w-3.5 shrink-0 text-gray-300"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          strokeWidth={1.5}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M15.666 3.888A2.25 2.25 0 0013.5 2.25h-3a2.25 2.25 0 00-2.166 1.638m7.332 0c.055.194.084.4.084.612v0a.75.75 0 01-.75.75H9.75a.75.75 0 01-.75-.75v0c0-.212.03-.418.084-.612m7.332 0c.646.049 1.288.11 1.927.184 1.1.128 1.907 1.077 1.907 2.185V19.5a2.25 2.25 0 01-2.25 2.25H6.75A2.25 2.25 0 014.5 19.5V6.257c0-1.108.806-2.057 1.907-2.185a48.208 48.208 0 011.927-.184"
          />
        </svg>
      </button>
    </section>
  )
}
