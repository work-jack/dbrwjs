import { useRef } from 'react'
import { useVirtualizer } from '@tanstack/react-virtual'
import { useUiStore } from '@/stores/uiStore'
import AcademyCard from './AcademyCard'
import ViewToggle from './ViewToggle'
import type { AcademySummary } from '@/types/academy'

interface AcademyListProps {
  academies: AcademySummary[]
  total: number
  isLoading: boolean
  onHoverAcademy?: (id: string | null) => void
}

function SkeletonCard() {
  return (
    <div className="animate-pulse rounded-2xl border border-gray-100 bg-white shadow-sm">
      {/* Thumbnail placeholder */}
      <div className="flex items-start gap-3 p-4 pb-3">
        <div className="h-16 w-16 shrink-0 rounded-xl bg-gray-200" />
        <div className="min-w-0 flex-1">
          <div className="h-4 w-3/4 rounded bg-gray-200" />
          <div className="mt-2 h-3 w-1/2 rounded bg-gray-200" />
          <div className="mt-2 h-3 w-1/3 rounded bg-gray-100" />
        </div>
      </div>
      {/* Category pills */}
      <div className="flex gap-2 px-4 pb-3">
        <div className="h-5 w-12 rounded-full bg-gray-100" />
        <div className="h-5 w-14 rounded-full bg-gray-100" />
      </div>
      {/* Action buttons */}
      <div className="flex gap-2 border-t border-gray-100 px-4 py-3">
        <div className="h-[44px] flex-1 rounded-xl bg-gray-100" />
        <div className="h-[44px] flex-1 rounded-xl bg-gray-100" />
      </div>
    </div>
  )
}

export default function AcademyList({ academies, total, isLoading, onHoverAcademy }: AcademyListProps) {
  const viewMode = useUiStore((s) => s.viewMode)
  const parentRef = useRef<HTMLDivElement>(null)

  const virtualizer = useVirtualizer({
    count: academies.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => (viewMode === 'card' ? 240 : 80),
    overscan: 5,
  })

  if (isLoading) {
    return (
      <div className="flex flex-col gap-3 px-4 pt-3">
        <div className="flex items-center justify-between">
          <div className="h-4 w-20 animate-pulse rounded bg-gray-200" />
          <ViewToggle />
        </div>
        <SkeletonCard />
        <SkeletonCard />
        <SkeletonCard />
      </div>
    )
  }

  if (academies.length === 0) {
    return (
      <div className="flex flex-col items-center px-4 pt-16 text-center">
        {/* Illustration-like icon */}
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gray-50">
          <svg className="h-10 w-10 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
          </svg>
        </div>
        <p className="mt-4 text-base font-semibold text-gray-900">검색 결과가 없습니다</p>
        <p className="mt-2 text-sm text-gray-500">
          다른 검색어나 필터를 시도해 보세요
        </p>
        <div className="mt-5 rounded-xl bg-blue-50 px-4 py-3">
          <p className="text-xs text-blue-600">
            Tip: 지역명이나 과목명으로 검색해 보세요
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col px-4 pt-3">
      {/* Header */}
      <div className="flex items-center justify-between pb-3">
        <span className="text-sm font-medium text-gray-700">
          {total}개 결과
        </span>
        <ViewToggle />
      </div>

      {/* Virtualized list */}
      <div
        ref={parentRef}
        className="flex-1 overflow-y-auto"
        style={{ maxHeight: 'calc(60vh - 130px)' }}
      >
        <div
          style={{
            height: `${virtualizer.getTotalSize()}px`,
            width: '100%',
            position: 'relative',
          }}
        >
          {virtualizer.getVirtualItems().map((virtualItem) => {
            const academy = academies[virtualItem.index]
            if (!academy) return null
            return (
              <div
                key={virtualItem.key}
                style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  width: '100%',
                  transform: `translateY(${virtualItem.start}px)`,
                }}
              >
                <div
                  className={viewMode === 'card' ? 'pb-3' : 'pb-2'}
                  onMouseEnter={() => onHoverAcademy?.(academy.id)}
                  onMouseLeave={() => onHoverAcademy?.(null)}
                >
                  <AcademyCard academy={academy} variant={viewMode} />
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
