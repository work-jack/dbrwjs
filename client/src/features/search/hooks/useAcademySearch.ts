import { useQuery } from '@tanstack/react-query'
import { searchAcademies } from '@/api/academies'
import { useSearchStore } from '@/stores/searchStore'
import { useLocationStore } from '@/stores/locationStore'

export function useAcademySearch(page = 1) {
  const query = useSearchStore((s) => s.query)
  const filters = useSearchStore((s) => s.filters)
  const location = useLocationStore((s) => s.currentLocation)

  return useQuery({
    queryKey: ['academies', 'search', query, filters, location?.lat, location?.lng, location?.radius, page],
    queryFn: () =>
      searchAcademies({
        query: query || undefined,
        category: filters.categories.length > 0 ? filters.categories.join(',') : undefined,
        ageMin: filters.ageMin ?? undefined,
        ageMax: filters.ageMax ?? undefined,
        sort: filters.sort,
        lat: location?.lat,
        lng: location?.lng,
        radius: location?.radius,
        page,
        limit: 20,
      }),
  })
}
