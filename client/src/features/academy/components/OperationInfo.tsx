import type { Academy } from '@/types/academy'

interface OperationInfoProps {
  academy: Academy
}

interface InfoRow {
  label: string
  value: string
  icon: React.ReactNode
}

export default function OperationInfo({ academy }: OperationInfoProps) {
  const rows: InfoRow[] = []

  if (academy.operating_hours) {
    rows.push({
      label: '운영시간',
      value: academy.operating_hours,
      icon: (
        <svg className="h-4 w-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
    })
  }

  if (academy.age_min != null || academy.age_max != null) {
    const ageText =
      academy.age_min != null && academy.age_max != null
        ? `${academy.age_min}세 ~ ${academy.age_max}세`
        : academy.age_min != null
          ? `${academy.age_min}세 이상`
          : `${academy.age_max!}세 이하`
    rows.push({
      label: '대상 연령',
      value: ageText,
      icon: (
        <svg className="h-4 w-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z" />
        </svg>
      ),
    })
  }

  if (academy.capacity != null) {
    rows.push({
      label: '정원',
      value: `${academy.capacity}명`,
      icon: (
        <svg className="h-4 w-4 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M18 18.72a9.094 9.094 0 003.741-.479 3 3 0 00-4.682-2.72m.94 3.198l.001.031c0 .225-.012.447-.037.666A11.944 11.944 0 0112 21c-2.17 0-4.207-.576-5.963-1.584A6.062 6.062 0 016 18.719m12 0a5.971 5.971 0 00-.941-3.197m0 0A5.995 5.995 0 0012 12.75a5.995 5.995 0 00-5.058 2.772m0 0a3 3 0 00-4.681 2.72 8.986 8.986 0 003.74.477m.94-3.197a5.971 5.971 0 00-.94 3.197M15 6.75a3 3 0 11-6 0 3 3 0 016 0zm6 3a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0zm-13.5 0a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0z" />
        </svg>
      ),
    })
  }

  rows.push({
    label: '주소',
    value: academy.address,
    icon: (
      <svg className="h-4 w-4 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 11-6 0 3 3 0 016 0z" />
        <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1115 0z" />
      </svg>
    ),
  })

  return (
    <section className="px-4 py-5">
      <div className="flex items-center gap-2">
        <svg className="h-5 w-5 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z" />
        </svg>
        <h2 className="text-base font-bold text-gray-900">기본 정보</h2>
      </div>
      <div className="mt-3 rounded-2xl border border-gray-100 bg-gray-50/50">
        <dl className="divide-y divide-gray-100">
          {rows.map((row) => (
            <div key={row.label} className="flex items-start gap-3 px-4 py-3">
              <div className="mt-0.5 shrink-0">{row.icon}</div>
              <dt className="w-16 shrink-0 text-sm font-medium text-gray-500">{row.label}</dt>
              <dd className="text-sm text-gray-800">{row.value}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}
