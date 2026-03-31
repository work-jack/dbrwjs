import { create } from 'zustand'

type ViewMode = 'card' | 'list'
type BottomSheetState = 'closed' | 'peek' | 'half' | 'full'

interface UiState {
  viewMode: ViewMode
  bottomSheetState: BottomSheetState
  setViewMode: (mode: ViewMode) => void
  setBottomSheetState: (state: BottomSheetState) => void
}

export const useUiStore = create<UiState>((set) => ({
  viewMode: 'card',
  bottomSheetState: 'peek',
  setViewMode: (viewMode) => set({ viewMode }),
  setBottomSheetState: (bottomSheetState) => set({ bottomSheetState }),
}))
