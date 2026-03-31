import type { Academy } from '@/types/academy'

interface OperationInfoProps {
  academy: Academy
}

export default function OperationInfo({ academy }: OperationInfoProps) {
  const op = academy.operation
  const hasInfo = op?.hours || op?.target || op?.capacity || academy.address

  if (!hasInfo) return null

  return (
    <section className="px-4 py-5">
      <div className="flex items-center gap-2">
        <svg className="h-5 w-5 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z" />
        </svg>
        <h2 className="text-base font-bold text-gray-900">기본 정보</h2>
      </div>
      <div className="mt-3 divide-y divide-gray-100 rounded-2xl bg-gray-50 p-1">
        {op?.hours && (
          <div className="flex items-center gap-3 px-4 py-3">
            <span className="text-xs text-gray-400 w-12 shrink-0">운영시간</span>
            <p className="text-sm text-gray-700">{op.hours}</p>
          </div>
        )}
        {op?.target && (
          <div className="flex items-center gap-3 px-4 py-3">
            <span className="text-xs text-gray-400 w-12 shrink-0">대상</span>
            <p className="text-sm text-gray-700">{op.target}</p>
          </div>
        )}
        {op?.capacity && (
          <div className="flex items-center gap-3 px-4 py-3">
            <span className="text-xs text-gray-400 w-12 shrink-0">정원</span>
            <p className="text-sm text-gray-700">{op.capacity}</p>
          </div>
        )}
        <div className="flex items-center gap-3 px-4 py-3">
          <span className="text-xs text-gray-400 w-12 shrink-0">주소</span>
          <p className="text-sm text-gray-700">{academy.address}</p>
        </div>
      </div>
    </section>
  )
}
