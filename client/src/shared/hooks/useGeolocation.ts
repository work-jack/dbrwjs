import { useEffect, useState } from 'react'
import { useLocationStore } from '@/stores/locationStore'

interface GeolocationState {
  lat: number | null
  lng: number | null
  loading: boolean
  error: string | null
}

export function useGeolocation() {
  const [state, setState] = useState<GeolocationState>({
    lat: null,
    lng: null,
    loading: true,
    error: null,
  })

  const setLocation = useLocationStore((s) => s.setLocation)

  useEffect(() => {
    if (!navigator.geolocation) {
      setState({
        lat: null,
        lng: null,
        loading: false,
        error: '이 브라우저에서는 위치 서비스를 지원하지 않습니다',
      })
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords
        setState({
          lat: latitude,
          lng: longitude,
          loading: false,
          error: null,
        })

        // Reverse geocoding is not available client-side without an API,
        // so we set placeholder dong/gu values.
        // In production, call a reverse-geocoding API to resolve dong/gu.
        setLocation({
          lat: latitude,
          lng: longitude,
          dong: '역삼동',
          gu: '강남구',
        })
      },
      (err) => {
        setState({
          lat: null,
          lng: null,
          loading: false,
          error: err.message,
        })
      },
      {
        enableHighAccuracy: false,
        timeout: 10000,
        maximumAge: 300000,
      }
    )
  }, [setLocation])

  return state
}
