import { create } from 'zustand'
import { toggleSaveAcademy } from '@/api/academies'

interface BookmarkState {
  savedIds: Set<string>
  loading: Set<string>
  toggleBookmark: (id: string) => Promise<void>
  isBookmarked: (id: string) => boolean
  isLoading: (id: string) => boolean
  loadFromServer: (ids: string[]) => void
}

// localStorage에서 복원
function loadSaved(): Set<string> {
  try {
    const saved = localStorage.getItem('yukjeon_bookmarks')
    if (saved) return new Set(JSON.parse(saved))
  } catch {
    // ignore
  }
  return new Set()
}

function persistSaved(ids: Set<string>) {
  try {
    localStorage.setItem('yukjeon_bookmarks', JSON.stringify([...ids]))
  } catch {
    // ignore
  }
}

export const useBookmarkStore = create<BookmarkState>((set, get) => ({
  savedIds: loadSaved(),
  loading: new Set(),

  toggleBookmark: async (id: string) => {
    // optimistic update
    const was = get().savedIds.has(id)
    const next = new Set(get().savedIds)
    if (was) {
      next.delete(id)
    } else {
      next.add(id)
    }
    set({ savedIds: next })
    persistSaved(next)

    // 서버 동기화
    set({ loading: new Set(get().loading).add(id) })
    try {
      const res = await toggleSaveAcademy(id)
      const serverSaved = res.data?.is_saved ?? !was
      const synced = new Set(get().savedIds)
      if (serverSaved) {
        synced.add(id)
      } else {
        synced.delete(id)
      }
      set({ savedIds: synced })
      persistSaved(synced)
    } catch {
      // 서버 실패 시 rollback
      const rollback = new Set(get().savedIds)
      if (was) {
        rollback.add(id)
      } else {
        rollback.delete(id)
      }
      set({ savedIds: rollback })
      persistSaved(rollback)
    } finally {
      const loadingNext = new Set(get().loading)
      loadingNext.delete(id)
      set({ loading: loadingNext })
    }
  },

  isBookmarked: (id: string) => get().savedIds.has(id),
  isLoading: (id: string) => get().loading.has(id),

  // 서버에서 저장 목록 로드 (로그인 시)
  loadFromServer: (ids: string[]) => {
    const next = new Set(ids)
    set({ savedIds: next })
    persistSaved(next)
  },
}))
