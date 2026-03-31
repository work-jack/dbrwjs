import { create } from 'zustand'

interface Location {
  lat: number
  lng: number
  dong: string
  gu: string
  radius?: number // 검색 반경 (미터)
}

interface LocationState {
  currentLocation: Location | null
  setLocation: (location: Location) => void
  resetLocation: () => void
}

const DEFAULT_LOCATION: Location = {
  lat: 37.4979,
  lng: 127.0276,
  dong: '역삼동',
  gu: '강남구',
  radius: 3000,
}

function loadSavedLocation(): Location {
  try {
    const saved = localStorage.getItem('yukjeon_last_location')
    if (saved) {
      const parsed = JSON.parse(saved)
      if (parsed.lat && parsed.lng) return parsed
    }
  } catch {
    // ignore
  }
  return DEFAULT_LOCATION
}

function saveLocation(location: Location) {
  try {
    localStorage.setItem('yukjeon_last_location', JSON.stringify(location))
  } catch {
    // ignore
  }
}

export const useLocationStore = create<LocationState>((set) => ({
  currentLocation: loadSavedLocation(),
  setLocation: (location) => {
    saveLocation(location)
    set({ currentLocation: location })
  },
  resetLocation: () => {
    localStorage.removeItem('yukjeon_last_location')
    set({ currentLocation: DEFAULT_LOCATION })
  },
}))
