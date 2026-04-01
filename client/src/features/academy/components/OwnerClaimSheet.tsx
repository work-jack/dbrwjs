import { useState } from 'react'
import { Drawer } from 'vaul'
import { useMutation } from '@tanstack/react-query'
import { claimAcademy } from '@/api/owner'

interface OwnerClaimSheetProps {
  open: boolean
  onClose: () => void
  academyId: string
  academyName: string
}

export default function OwnerClaimSheet({
  open,
  onClose,
  academyId,
  academyName,
}: OwnerClaimSheetProps) {
  const [businessRegUrl, setBusinessRegUrl] = useState('')
  const [contactPhone, setContactPhone] = useState('')
  const [contactName, setContactName] = useState('')

  const mutation = useMutation({
    mutationFn: () =>
      claimAcademy({
        academy_id: academyId,
        business_registration_url: businessRegUrl,
        contact_phone: contactPhone,
        contact_name: contactName,
      }),
    onSuccess: () => {
      setBusinessRegUrl('')
      setContactPhone('')
      setContactName('')
      onClose()
    },
  })

  const isValid =
    businessRegUrl.length >= 5 &&
    contactPhone.length >= 8 &&
    contactName.length >= 1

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
            원장 인증 신청
          </Drawer.Title>

          <div className="mt-4 space-y-4 px-6">
            {/* Academy name (read-only) */}
            <div>
              <label className="block text-sm font-medium text-gray-700">
                학원명
              </label>
              <p className="mt-1 rounded-xl border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-gray-700">
                {academyName}
              </p>
            </div>

            {/* Business registration URL */}
            <div>
              <label
                htmlFor="biz-reg-url"
                className="block text-sm font-medium text-gray-700"
              >
                사업자등록증 이미지 URL
              </label>
              <input
                id="biz-reg-url"
                type="url"
                value={businessRegUrl}
                onChange={(e) => setBusinessRegUrl(e.target.value)}
                placeholder="https://..."
                className="mt-1.5 w-full rounded-xl border border-gray-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              />
            </div>

            {/* Contact phone */}
            <div>
              <label
                htmlFor="contact-phone"
                className="block text-sm font-medium text-gray-700"
              >
                연락처
              </label>
              <input
                id="contact-phone"
                type="tel"
                value={contactPhone}
                onChange={(e) => setContactPhone(e.target.value)}
                placeholder="010-1234-5678"
                className="mt-1.5 w-full rounded-xl border border-gray-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              />
            </div>

            {/* Contact name */}
            <div>
              <label
                htmlFor="contact-name"
                className="block text-sm font-medium text-gray-700"
              >
                담당자명
              </label>
              <input
                id="contact-name"
                type="text"
                value={contactName}
                onChange={(e) => setContactName(e.target.value)}
                placeholder="홍길동"
                className="mt-1.5 w-full rounded-xl border border-gray-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              />
            </div>

            {mutation.isSuccess && (
              <p className="text-sm text-green-600">
                인증 요청이 접수되었습니다!
              </p>
            )}

            {mutation.isError && (
              <p className="text-sm text-red-500">
                {(mutation.error as { message?: string })?.message ||
                  '요청에 실패했습니다. 다시 시도해주세요.'}
              </p>
            )}

            <p className="text-xs text-gray-400">
              관리자 확인 후 승인됩니다 (1~2 영업일)
            </p>
          </div>

          <div className="mt-5 flex flex-col gap-2 px-6">
            <button
              type="button"
              disabled={!isValid || mutation.isPending}
              onClick={() => mutation.mutate()}
              className="flex min-h-[48px] w-full items-center justify-center rounded-xl bg-blue-500 text-base font-semibold text-white disabled:opacity-50 active:bg-blue-600"
            >
              {mutation.isPending ? '신청 중...' : '인증 신청'}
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
