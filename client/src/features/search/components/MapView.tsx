import { useRef, useEffect, useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useKakaoMap } from '@/shared/hooks/useKakaoMap'
import { useLocationStore } from '@/stores/locationStore'
import { useSearchStore } from '@/stores/searchStore'
import { useMapMarkers } from '../hooks/useMapMarkers'
import Spinner from '@/shared/components/Spinner'
import type { MapAcademyItem, MapBounds } from '@/types/academy'

const CATEGORY_LABELS: Record<string, string> = {
  math: '수학',
  english: '영어',
  korean: '국어',
  art: '미술',
  music: '음악',
  physical: '체육',
  coding: '코딩',
  science: '과학',
  language_dev: '언어발달',
  arts_sports: '예체능',
  development_center: '발달센터',
  play_class: '놀이교실',
  sensory: '감각통합',
  infant_physical: '영유아체육',
  etc: '기타',
}

function getCategoryLabel(slug: string): string {
  return CATEGORY_LABELS[slug] ?? slug
}

interface MapViewProps {
  hoveredAcademyId?: string | null
}

export default function MapView({ hoveredAcademyId }: MapViewProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<kakao.maps.Map | null>(null)
  const markersRef = useRef<kakao.maps.Marker[]>([])
  const clustererRef = useRef<kakao.maps.MarkerClusterer | null>(null)
  const overlayRef = useRef<kakao.maps.CustomOverlay | null>(null)
  const markerDataRef = useRef<Map<kakao.maps.Marker, MapAcademyItem>>(new Map())
  const hoverOverlayRef = useRef<kakao.maps.CustomOverlay | null>(null)
  const navigate = useNavigate()

  const { isLoaded, error: sdkError } = useKakaoMap()
  const location = useLocationStore((s) => s.currentLocation)
  const setLocation = useLocationStore((s) => s.setLocation)
  const setFilter = useSearchStore((s) => s.setFilter)

  const [selectedAcademy, setSelectedAcademy] = useState<MapAcademyItem | null>(null)
  const [mapBounds, setMapBounds] = useState<MapBounds | null>(null)
  const [showReSearch, setShowReSearch] = useState(false)

  const { data: mapData } = useMapMarkers(mapBounds)

  const center = location ?? { lat: 37.4979, lng: 127.0276 }

  const getBounds = useCallback((): MapBounds | null => {
    const map = mapRef.current
    if (!map) return null
    const bounds = map.getBounds()
    const sw = bounds.getSouthWest()
    const ne = bounds.getNorthEast()
    return {
      swLat: sw.getLat(),
      swLng: sw.getLng(),
      neLat: ne.getLat(),
      neLng: ne.getLng(),
    }
  }, [])

  // Initialize map
  useEffect(() => {
    if (!isLoaded || !containerRef.current || mapRef.current) return

    const map = new kakao.maps.Map(containerRef.current, {
      center: new kakao.maps.LatLng(center.lat, center.lng),
      level: 5,
    })
    mapRef.current = map

    const initialBounds = getBounds()
    if (initialBounds) setMapBounds(initialBounds)

    kakao.maps.event.addListener(map, 'dragend', () => {
      setShowReSearch(true)
    })
    kakao.maps.event.addListener(map, 'zoom_changed', () => {
      setShowReSearch(true)
    })
    // 지도 클릭 시 선택 해제
    kakao.maps.event.addListener(map, 'click', () => {
      setSelectedAcademy(null)
      if (overlayRef.current) overlayRef.current.setMap(null)
    })
  }, [isLoaded, center.lat, center.lng, getBounds])

  // 재검색
  const handleReSearch = useCallback(() => {
    const map = mapRef.current
    if (!map) return
    const bounds = getBounds()
    if (bounds) {
      setMapBounds(bounds)
      setShowReSearch(false)
      setSelectedAcademy(null)
      if (overlayRef.current) overlayRef.current.setMap(null)

      const c = map.getCenter()
      // 지도 영역 크기로 검색 반경 계산
      const latDiff = Math.abs(bounds.neLat - bounds.swLat)
      const radius = Math.round(latDiff * 111000 / 2) // 위도 1도 ≈ 111km
      setLocation({ lat: c.getLat(), lng: c.getLng(), dong: '', gu: '', radius: Math.min(radius, 10000) })
      // 카테고리 필터 초기화 → 새 위치의 전체 카테고리 로드
      setFilter('categories', [])
    }
  }, [getBounds, setLocation, setFilter])

  // 같은 좌표(완전히 겹치는)의 업체만 찾기
  function findOverlapping(target: MapAcademyItem, all: MapAcademyItem[]): MapAcademyItem[] {
    const THRESHOLD = 0.00005 // 약 5m — 실제로 겹치는 마커만
    return all.filter(
      (a) =>
        a.id !== target.id &&
        Math.abs(a.lat - target.lat) < THRESHOLD &&
        Math.abs(a.lng - target.lng) < THRESHOLD
    )
  }

  // 툴팁 HTML — 마커 위에 표시, 잘리지 않게
  function buildTooltipHtml(items: MapAcademyItem[]): string {
    const lines = items.map((a) => {
      const cat = a.category_slugs.map(getCategoryLabel).join(', ')
      return `<div style="padding:2px 0;"><span style="color:#3B82F6;font-size:10px;">${cat}</span> <span style="font-size:12px;font-weight:600;">${a.name}</span></div>`
    })
    return `<div style="background:white;border:1px solid #e5e7eb;border-radius:8px;padding:8px 12px;font-size:12px;line-height:1.6;box-shadow:0 2px 8px rgba(0,0,0,0.15);white-space:nowrap;position:relative;">
      ${lines.join('')}
      <div style="position:absolute;bottom:-6px;left:50%;transform:translateX(-50%);width:12px;height:12px;background:white;border-right:1px solid #e5e7eb;border-bottom:1px solid #e5e7eb;transform:translateX(-50%) rotate(45deg);"></div>
    </div>`
  }

  // 마커 업데이트 — 개별 표시, 겹치는 것만 hover에서 합침
  const updateMarkers = useCallback(
    (academies: MapAcademyItem[]) => {
      const map = mapRef.current
      if (!map) return

      // 기존 정리
      for (const marker of markersRef.current) {
        marker.setMap(null)
      }
      markersRef.current = []
      markerDataRef.current.clear()
      if (overlayRef.current) {
        overlayRef.current.setMap(null)
        overlayRef.current = null
      }

      for (const academy of academies) {
        const position = new kakao.maps.LatLng(academy.lat, academy.lng)
        const marker = new kakao.maps.Marker({ position, map })

        markerDataRef.current.set(marker, academy)

        // hover → 자기 자신 + 겹치는 마커만 표시
        kakao.maps.event.addListener(marker, 'mouseover', () => {
          if (overlayRef.current) overlayRef.current.setMap(null)

          const overlapping = findOverlapping(academy, academies)
          const items = [academy, ...overlapping]
          const html = buildTooltipHtml(items)

          const overlay = new kakao.maps.CustomOverlay({
            content: html,
            position,
            xAnchor: 0.5,
            yAnchor: 1.3,
            zIndex: 10,
          })
          overlay.setMap(map)
          overlayRef.current = overlay
        })

        kakao.maps.event.addListener(marker, 'mouseout', () => {
          if (!selectedAcademy || selectedAcademy.id !== academy.id) {
            if (overlayRef.current) {
              overlayRef.current.setMap(null)
              overlayRef.current = null
            }
          }
        })

        kakao.maps.event.addListener(marker, 'click', () => {
          setSelectedAcademy(academy)
        })

        markersRef.current.push(marker)
      }
    },
    [selectedAcademy]
  )

  // Adjust map zoom level when radius changes
  useEffect(() => {
    const map = mapRef.current
    if (!map || !location?.radius) return

    const radiusToLevel: Record<number, number> = {
      500: 4,
      1000: 5,
      2000: 6,
      3000: 7,
      5000: 8,
    }
    const level = radiusToLevel[location.radius]
    if (level !== undefined && map.getLevel() !== level) {
      map.setLevel(level)
    }
  }, [location?.radius])

  useEffect(() => {
    if (!isLoaded || !mapRef.current) return
    const raw = mapData?.data
    const academies: MapAcademyItem[] = Array.isArray(raw) ? raw : (raw as any)?.items ?? []
    updateMarkers(academies)
  }, [isLoaded, mapData, updateMarkers])

  // 리스트 카드 호버 시 해당 마커에 툴팁 표시
  useEffect(() => {
    if (hoverOverlayRef.current) {
      hoverOverlayRef.current.setMap(null)
      hoverOverlayRef.current = null
    }

    if (!mapRef.current || !hoveredAcademyId) return

    for (const [marker, academy] of markerDataRef.current) {
      if (academy.id === hoveredAcademyId) {
        const content = buildTooltipHtml([academy])
        const overlay = new kakao.maps.CustomOverlay({
          content,
          position: marker.getPosition(),
          xAnchor: 0.5,
          yAnchor: 1.3,
          zIndex: 10,
        })
        // 기존 마커 호버 오버레이 제거 (충돌 방지)
        if (overlayRef.current) {
          overlayRef.current.setMap(null)
          overlayRef.current = null
        }
        overlay.setMap(mapRef.current)
        hoverOverlayRef.current = overlay
        break
      }
    }
  }, [hoveredAcademyId])

  if (sdkError) {
    return (
      <div className="flex h-[40vh] items-center justify-center bg-gray-100">
        <div className="text-center">
          <svg className="mx-auto h-10 w-10 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 6.75V15m6-6v8.25m.503 3.498l4.875-2.437c.381-.19.622-.58.622-1.006V4.82c0-.836-.88-1.38-1.628-1.006l-3.869 1.934c-.317.159-.69.159-1.006 0L9.503 3.252a1.125 1.125 0 00-1.006 0L3.622 5.689C3.24 5.88 3 6.27 3 6.695V19.18c0 .836.88 1.38 1.628 1.006l3.869-1.934c.317-.159.69-.159 1.006 0l4.994 2.497c.317.158.69.158 1.006 0z" />
          </svg>
          <p className="mt-2 text-sm text-gray-500">지도를 불러올 수 없습니다</p>
          <p className="mt-1 text-xs text-gray-400">{sdkError}</p>
        </div>
      </div>
    )
  }

  if (!isLoaded) {
    return (
      <div className="flex h-[40vh] items-center justify-center bg-gray-100">
        <Spinner className="h-8 w-8" />
      </div>
    )
  }

  return (
    <div className="relative h-[40vh]">
      <div ref={containerRef} className="h-full w-full" />

      {showReSearch && (
        <button
          type="button"
          onClick={handleReSearch}
          className="absolute left-1/2 top-3 z-10 -translate-x-1/2 rounded-full bg-white px-4 py-2 text-sm font-medium text-blue-600 shadow-lg active:bg-blue-50"
        >
          이 위치에서 재검색
        </button>
      )}

      {/* 마커 클릭 시 하단 카드 */}
      {selectedAcademy && (
        <div className="absolute bottom-3 left-3 right-3 z-10 rounded-2xl border border-gray-200 bg-white p-3 shadow-lg">
          <button
            type="button"
            onClick={() => {
              setSelectedAcademy(null)
              if (overlayRef.current) overlayRef.current.setMap(null)
            }}
            className="absolute right-2 top-2 flex h-7 w-7 items-center justify-center rounded-full text-gray-400 active:bg-gray-100"
          >
            <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>

          <button
            type="button"
            onClick={() => navigate(`/academy/${selectedAcademy.id}`)}
            className="flex w-full items-center gap-3 text-left"
          >
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap gap-1 mb-1">
                {selectedAcademy.category_slugs.map((slug) => (
                  <span
                    key={slug}
                    className="rounded-full bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-600"
                  >
                    {getCategoryLabel(slug)}
                  </span>
                ))}
              </div>
              <p className="text-sm font-bold text-gray-900">{selectedAcademy.name}</p>
              <div className="mt-1 flex items-center gap-1 text-xs text-gray-500">
                <svg className="h-3 w-3 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span>{(selectedAcademy.rating_avg ?? 0).toFixed(1)}</span>
              </div>
            </div>
            <svg className="h-5 w-5 shrink-0 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
            </svg>
          </button>
        </div>
      )}
    </div>
  )
}
