import { useState } from 'react'
import { Drawer } from 'vaul'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { submitBlogReview } from '@/api/blogReviews'

function detectSource(url: string): string | null {
  if (/blog\.naver\.com|m\.blog\.naver\.com|naver\.me/.test(url)) {
    return 'naver_blog'
  }
  if (/tistory\.com/.test(url)) {
    return 'tistory'
  }
  if (url.length > 10) {
    return 'other'
  }
  return null
}

function sourceBadge(source: string | null) {
  if (!source) return null

  const labels: Record<string, { text: string; color: string }> = {
    naver_blog: { text: '네이버 블로그', color: 'bg-green-100 text-green-700' },
    tistory: { text: '티스토리', color: 'bg-orange-100 text-orange-700' },
    other: { text: '기타 블로그', color: 'bg-gray-100 text-gray-600' },
  }

  const info = labels[source]
  if (!info) return null

  return (
    <span
      className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${info.color}`}
    >
      {info.text}
    </span>
  )
}

interface BlogReviewSubmitSheetProps {
  open: boolean
  onClose: () => void
  academyId: string
}

export default function BlogReviewSubmitSheet({
  open,
  onClose,
  academyId,
}: BlogReviewSubmitSheetProps) {
  const [url, setUrl] = useState('')
  const queryClient = useQueryClient()

  const detectedSource = detectSource(url)

  const mutation = useMutation({
    mutationFn: () => submitBlogReview(academyId, url),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['blogReviews', academyId] })
      setUrl('')
      onClose()
    },
  })

  const isValid = url.length >= 10 && /^https?:\/\//.test(url)

  return (
    <Drawer.Root
      open={open}
      onOpenChange={(o) => {
        if (!o) {
          mutation.reset()
          onClose()
        }
      }}
    >
      <Drawer.Portal>
        <Drawer.Overlay className="fixed inset-0 z-50 bg-black/40" />
        <Drawer.Content className="fixed inset-x-0 bottom-0 z-50 flex flex-col rounded-t-2xl bg-white pb-[env(safe-area-inset-bottom,16px)]">
          <div className="mx-auto mt-3 h-1 w-10 rounded-full bg-gray-300" />
          <Drawer.Title className="mt-4 text-center text-lg font-bold text-gray-900">
            블로그 후기 등록
          </Drawer.Title>

          <div className="mt-4 px-6">
            <label
              htmlFor="blog-url"
              className="block text-sm font-medium text-gray-700"
            >
              블로그 URL
            </label>
            <input
              id="blog-url"
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://blog.naver.com/..."
              className="mt-1.5 w-full rounded-xl border border-gray-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
            />

            {detectedSource && (
              <div className="mt-2">{sourceBadge(detectedSource)}</div>
            )}

            {mutation.isError && (
              <p className="mt-2 text-sm text-red-500">
                {(mutation.error as { message?: string })?.message ||
                  '등록에 실패했습니다. 다시 시도해주세요.'}
              </p>
            )}

            <p className="mt-3 text-xs text-gray-400">
              관리자 승인 후 노출됩니다
            </p>
          </div>

          <div className="mt-5 flex flex-col gap-2 px-6">
            <button
              type="button"
              disabled={!isValid || mutation.isPending}
              onClick={() => mutation.mutate()}
              className="flex min-h-[48px] w-full items-center justify-center rounded-xl bg-blue-500 text-base font-semibold text-white disabled:opacity-50 active:bg-blue-600"
            >
              {mutation.isPending ? '등록 중...' : '등록하기'}
            </button>
            <button
              type="button"
              onClick={onClose}
              className="min-h-[44px] rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
            >
              닫기
            </button>
          </div>
        </Drawer.Content>
      </Drawer.Portal>
    </Drawer.Root>
  )
}
