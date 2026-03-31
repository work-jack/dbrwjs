import { useEffect, useState, useCallback } from 'react'
import { useSearchParams } from 'react-router-dom'
import { getAdminReviews, updateReviewStatus, type AdminReviewItem } from '@/api/admin'
import type { PaginationMeta } from '@/types/api'

const STATUS_TABS = [
  { value: '', label: '전체' },
  { value: 'visible', label: '정상' },
  { value: 'reported', label: '신고됨' },
  { value: 'hidden', label: '숨김' },
]

export default function ReviewManagePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [items, setItems] = useState<AdminReviewItem[]>([])
  const [pagination, setPagination] = useState<PaginationMeta | null>(null)
  const [loading, setLoading] = useState(true)

  const currentStatus = searchParams.get('status') || ''
  const currentPage = Number(searchParams.get('page')) || 1

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const res = await getAdminReviews({
        status: searchParams.get('status') || undefined,
        page: currentPage,
        size: 20,
      })
      setItems(res.data.items)
      setPagination(res.data.pagination)
    } catch {
      // error handled silently
    } finally {
      setLoading(false)
    }
  }, [searchParams, currentPage])

  useEffect(() => {
    fetchData()
  }, [fetchData])

  const handleStatusFilter = (status: string) => {
    const params = new URLSearchParams(searchParams)
    if (status) params.set('status', status)
    else params.delete('status')
    params.set('page', '1')
    setSearchParams(params)
  }

  const handlePageChange = (page: number) => {
    const params = new URLSearchParams(searchParams)
    params.set('page', String(page))
    setSearchParams(params)
  }

  const handleAction = async (id: string, action: string) => {
    const labels: Record<string, string> = {
      visible: '정상으로 복원',
      hidden: '숨김 처리',
      deleted: '삭제',
      cleared: '신고 해제',
    }
    if (!confirm(`${labels[action] || action}하시겠습니까?`)) return

    try {
      await updateReviewStatus(id, { status: action })
      fetchData()
    } catch {
      alert('처리에 실패했습니다.')
    }
  }

  const statusBadge = (status: string) => {
    const colors: Record<string, string> = {
      visible: 'bg-green-100 text-green-700',
      reported: 'bg-red-100 text-red-700',
      hidden: 'bg-gray-100 text-gray-600',
      deleted: 'bg-red-200 text-red-800',
    }
    const labels: Record<string, string> = {
      visible: '정상',
      reported: '신고됨',
      hidden: '숨김',
      deleted: '삭제됨',
    }
    return (
      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${colors[status] || 'bg-gray-100 text-gray-600'}`}>
        {labels[status] || status}
      </span>
    )
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">리뷰 관리</h1>

      {/* Status Tabs */}
      <div className="flex gap-1 border-b border-gray-200">
        {STATUS_TABS.map((tab) => (
          <button
            key={tab.value}
            onClick={() => handleStatusFilter(tab.value)}
            className={`px-4 py-2 text-sm font-medium ${
              currentStatus === tab.value
                ? 'border-b-2 border-blue-600 text-blue-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Table */}
      {loading ? (
        <p className="py-8 text-center text-gray-500">로딩 중...</p>
      ) : items.length === 0 ? (
        <p className="py-8 text-center text-gray-500">리뷰가 없습니다.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-3 py-2 font-medium text-gray-600">교육기관</th>
                <th className="px-3 py-2 font-medium text-gray-600">작성자</th>
                <th className="px-3 py-2 font-medium text-gray-600">평점</th>
                <th className="px-3 py-2 font-medium text-gray-600">내용</th>
                <th className="px-3 py-2 font-medium text-gray-600">상태</th>
                <th className="px-3 py-2 font-medium text-gray-600">신고수</th>
                <th className="px-3 py-2 font-medium text-gray-600">작성일</th>
                <th className="px-3 py-2 font-medium text-gray-600">관리</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="max-w-[150px] truncate px-3 py-2 font-medium text-gray-900">
                    {item.academy.name}
                  </td>
                  <td className="px-3 py-2 text-gray-600">
                    {item.user?.nickname || '(탈퇴 사용자)'}
                  </td>
                  <td className="px-3 py-2 text-gray-600">{'★'.repeat(item.rating)}</td>
                  <td className="max-w-[250px] truncate px-3 py-2 text-gray-600">
                    {item.content}
                  </td>
                  <td className="px-3 py-2">{statusBadge(item.status)}</td>
                  <td className="px-3 py-2 text-gray-600">
                    {item.report_count > 0 && (
                      <span className="font-medium text-red-600">{item.report_count}</span>
                    )}
                  </td>
                  <td className="px-3 py-2 text-gray-500">
                    {new Date(item.created_at).toLocaleDateString('ko-KR')}
                  </td>
                  <td className="px-3 py-2">
                    <div className="flex gap-1">
                      {item.status === 'reported' && (
                        <button
                          onClick={() => handleAction(item.id, 'cleared')}
                          className="rounded bg-green-100 px-2 py-1 text-xs text-green-700 hover:bg-green-200"
                        >
                          해제
                        </button>
                      )}
                      {item.status !== 'hidden' && (
                        <button
                          onClick={() => handleAction(item.id, 'hidden')}
                          className="rounded bg-gray-100 px-2 py-1 text-xs text-gray-600 hover:bg-gray-200"
                        >
                          숨김
                        </button>
                      )}
                      {item.status === 'hidden' && (
                        <button
                          onClick={() => handleAction(item.id, 'visible')}
                          className="rounded bg-blue-100 px-2 py-1 text-xs text-blue-700 hover:bg-blue-200"
                        >
                          복원
                        </button>
                      )}
                      <button
                        onClick={() => handleAction(item.id, 'deleted')}
                        className="rounded bg-red-100 px-2 py-1 text-xs text-red-600 hover:bg-red-200"
                      >
                        삭제
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      {pagination && pagination.total_pages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <button
            disabled={currentPage <= 1}
            onClick={() => handlePageChange(currentPage - 1)}
            className="rounded border border-gray-300 px-3 py-1 text-sm disabled:opacity-50"
          >
            이전
          </button>
          <span className="text-sm text-gray-600">
            {currentPage} / {pagination.total_pages}
          </span>
          <button
            disabled={currentPage >= pagination.total_pages}
            onClick={() => handlePageChange(currentPage + 1)}
            className="rounded border border-gray-300 px-3 py-1 text-sm disabled:opacity-50"
          >
            다음
          </button>
        </div>
      )}
    </div>
  )
}
