import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getDashboard, type DashboardData } from '@/api/admin'

function StatCard({ label, value, sub }: { label: string; value: number; sub?: string }) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className="mt-1 text-2xl font-bold text-gray-900">{value.toLocaleString()}</p>
      {sub && <p className="mt-1 text-xs text-gray-400">{sub}</p>}
    </div>
  )
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getDashboard()
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <p className="py-8 text-center text-gray-500">로딩 중...</p>
  }

  if (!data) {
    return <p className="py-8 text-center text-red-500">데이터를 불러올 수 없습니다.</p>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">대시보드</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard
          label="총 교육기관"
          value={data.total_academies}
          sub={`최근 7일 +${data.recent_stats.new_academies_7d}`}
        />
        <StatCard
          label="총 리뷰"
          value={data.total_reviews}
          sub={`최근 7일 +${data.recent_stats.new_reviews_7d}`}
        />
        <StatCard
          label="총 사용자"
          value={data.total_users}
          sub={`최근 7일 +${data.recent_stats.new_users_7d}`}
        />
        <StatCard
          label="대기 중 업체 요청"
          value={data.pending_requests}
        />
      </div>

      {/* Alert Cards */}
      {(data.reported_reviews > 0 || data.pending_requests > 0) && (
        <div className="space-y-2">
          <h2 className="text-lg font-semibold text-gray-900">처리 필요</h2>
          <div className="flex flex-wrap gap-3">
            {data.reported_reviews > 0 && (
              <Link
                to="/admin/reviews?status=reported"
                className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 hover:bg-red-100"
              >
                신고된 리뷰 {data.reported_reviews}건
              </Link>
            )}
            {data.pending_requests > 0 && (
              <Link
                to="/admin/requests?status=pending"
                className="rounded-lg border border-yellow-200 bg-yellow-50 px-4 py-3 text-sm text-yellow-700 hover:bg-yellow-100"
              >
                대기 중 업체 요청 {data.pending_requests}건
              </Link>
            )}
          </div>
        </div>
      )}

      {/* Quick Links */}
      <div className="space-y-2">
        <h2 className="text-lg font-semibold text-gray-900">관리 메뉴</h2>
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <Link
            to="/admin/academies"
            className="rounded-lg border border-gray-200 bg-white p-4 text-center text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            교육기관 관리
          </Link>
          <Link
            to="/admin/reviews"
            className="rounded-lg border border-gray-200 bg-white p-4 text-center text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            리뷰 관리
          </Link>
          <Link
            to="/admin/requests"
            className="rounded-lg border border-gray-200 bg-white p-4 text-center text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            업체 요청 관리
          </Link>
          <Link
            to="/admin/academies/new"
            className="rounded-lg border border-gray-200 bg-white p-4 text-center text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            교육기관 등록
          </Link>
        </div>
      </div>
    </div>
  )
}
