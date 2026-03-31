import type { Academy } from '@/types/academy'

interface CostInfoProps {
  academy: Academy
}

export default function CostInfo({ academy }: CostInfoProps) {
  const cost = academy.cost
  const hasCost = cost?.monthly_cost != null || cost?.label

  if (!hasCost) {
    return (
      <section className="px-4 py-5">
        <div className="flex items-center gap-2">
          <svg className="h-5 w-5 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <h2 className="text-base font-bold text-gray-900">비용 정보</h2>
        </div>
        <p className="mt-3 text-sm text-gray-400">비용 정보가 없습니다</p>
      </section>
    )
  }

  return (
    <section className="px-4 py-5">
      <div className="flex items-center gap-2">
        <svg className="h-5 w-5 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <h2 className="text-base font-bold text-gray-900">비용 정보</h2>
      </div>
      <div className="mt-3 rounded-2xl border border-blue-100 bg-blue-50/50 p-4">
        {cost?.label && (
          <p className="text-lg font-bold text-blue-700">{cost.label}</p>
        )}
        {cost?.monthly_cost != null && !cost?.label && (
          <p className="text-lg font-bold text-blue-700">
            월 {Math.round(cost.monthly_cost / 10000)}만원
          </p>
        )}
      </div>
    </section>
  )
}
