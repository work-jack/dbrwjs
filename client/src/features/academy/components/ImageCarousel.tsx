import { useRef, useState, useCallback } from 'react'

interface ImageCarouselProps {
  images: string[]
}

function Placeholder() {
  return (
    <div className="flex h-[120px] w-full items-center justify-center bg-gradient-to-r from-orange-50 to-amber-50">
      <img src="/favicon.svg" alt="" className="h-16 w-16" />
    </div>
  )
}

export default function ImageCarousel({ images }: ImageCarouselProps) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const [current, setCurrent] = useState(0)
  const [failedImages, setFailedImages] = useState<Set<number>>(new Set())

  const handleScroll = useCallback(() => {
    const el = scrollRef.current
    if (!el) return
    const idx = Math.round(el.scrollLeft / el.clientWidth)
    setCurrent(idx)
  }, [])

  const handleImageError = useCallback((index: number) => {
    setFailedImages((prev) => new Set(prev).add(index))
  }, [])

  // 유효한 이미지만 필터링
  const validImages = images.filter((_, i) => !failedImages.has(i))

  if (images.length === 0 || validImages.length === 0) {
    return <Placeholder />
  }

  return (
    <div className="relative">
      <div
        ref={scrollRef}
        onScroll={handleScroll}
        className="no-scrollbar flex snap-x snap-mandatory overflow-x-auto"
      >
        {images.map((src, i) =>
          failedImages.has(i) ? null : (
            <img
              key={i}
              src={src}
              alt={`교육기관 사진 ${i + 1}`}
              className="h-[200px] w-full shrink-0 snap-center object-cover"
              onError={() => handleImageError(i)}
            />
          )
        )}
      </div>
      {validImages.length > 1 && (
        <div className="absolute bottom-3 right-3 rounded-full bg-black/50 px-2.5 py-1 text-xs font-medium text-white">
          {current + 1}/{validImages.length}
        </div>
      )}
    </div>
  )
}
