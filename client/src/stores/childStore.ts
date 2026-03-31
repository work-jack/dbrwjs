import { create } from 'zustand'
import type { Child } from '@/types/user'

interface ChildState {
  children: Child[]
  addChild: (child: Child) => void
  updateChild: (id: string, updates: Partial<Child>) => void
  removeChild: (id: string) => void
}

export const useChildStore = create<ChildState>((set) => ({
  children: [],
  addChild: (child) =>
    set((state) => ({ children: [...state.children, child] })),
  updateChild: (id, updates) =>
    set((state) => ({
      children: state.children.map((c) =>
        c.id === id ? { ...c, ...updates } : c
      ),
    })),
  removeChild: (id) =>
    set((state) => ({
      children: state.children.filter((c) => c.id !== id),
    })),
}))
