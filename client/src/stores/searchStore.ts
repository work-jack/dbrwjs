import { create } from 'zustand'

interface SearchFilters {
  categories: string[]
  ageMin: number | null
  ageMax: number | null
  sort: 'distance' | 'rating' | 'cost'
}

interface SearchState {
  query: string
  filters: SearchFilters
  setQuery: (query: string) => void
  setFilter: <K extends keyof SearchFilters>(key: K, value: SearchFilters[K]) => void
  toggleCategory: (slug: string) => void
  clearCategories: () => void
  resetFilters: () => void
}

const defaultFilters: SearchFilters = {
  categories: [],
  ageMin: null,
  ageMax: null,
  sort: 'distance',
}

export const useSearchStore = create<SearchState>((set) => ({
  query: '',
  filters: { ...defaultFilters },
  setQuery: (query) => set({ query }),
  setFilter: (key, value) =>
    set((state) => ({
      filters: { ...state.filters, [key]: value },
    })),
  toggleCategory: (slug) =>
    set((state) => {
      const current = state.filters.categories
      const next = current.includes(slug)
        ? current.filter((s) => s !== slug)
        : [...current, slug]
      return { filters: { ...state.filters, categories: next } }
    }),
  clearCategories: () =>
    set((state) => ({
      filters: { ...state.filters, categories: [] },
    })),
  resetFilters: () => set({ filters: { ...defaultFilters } }),
}))
