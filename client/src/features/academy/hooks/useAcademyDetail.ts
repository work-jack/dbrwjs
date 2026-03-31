import { useQuery } from '@tanstack/react-query'
import { getAcademyDetail } from '@/api/academies'

export function useAcademyDetail(id: string) {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['academyDetail', id],
    queryFn: () => getAcademyDetail(id),
    enabled: !!id,
    staleTime: 60_000,
  })

  return {
    academy: data?.data ?? null,
    isLoading,
    error,
    refetch,
  }
}
