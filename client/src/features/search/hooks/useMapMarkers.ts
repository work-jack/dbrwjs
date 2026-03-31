import { useQuery } from '@tanstack/react-query'
import { getMapAcademies } from '@/api/academies'
import { useSearchStore } from '@/stores/searchStore'
import { useLocationStore } from '@/stores/locationStore'
import type { MapBounds } from '@/types/academy'

const SEOUL_DEFAULT = { lat: 37.4979, lng: 127.0276 }
const DEFAULT_OFFSET = 0.02

export function useMapMarkers(bounds?: MapBounds | null) {
  const filters = useSearchStore((s) => s.filters)
  const location = useLocationStore((s) => s.currentLocation)

  const center = location ?? SEOUL_DEFAULT

  const effectiveBounds: MapBounds = bounds ?? {
    swLat: center.lat - DEFAULT_OFFSET,
    swLng: center.lng - DEFAULT_OFFSET,
    neLat: center.lat + DEFAULT_OFFSET,
    neLng: center.lng + DEFAULT_OFFSET,
  }

  return useQuery({
    queryKey: ['academies', 'map', effectiveBounds, filters.categories, filters.ageMin, filters.ageMax],
    queryFn: () =>
      getMapAcademies({
        ...effectiveBounds,
        category: filters.categories.length > 0 ? filters.categories.join(',') : undefined,
        ageMin: filters.ageMin ?? undefined,
        ageMax: filters.ageMax ?? undefined,
      }),
  })
}
