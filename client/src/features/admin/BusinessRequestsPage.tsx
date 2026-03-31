import { useEffect, useState, useCallback } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  getBusinessRequests,
  processBusinessRequest,
  type BusinessRequestItem,
} from '@/api/admin'
import type { PaginationMeta } from '@/types/api'

const STATUS_TABS = [
  { value: 'pending', label: '대기' },
  { value: '', label: '전체' },
  { value: 'approved', label: '승인' },
  { value: 'rejected', label: '거부' },
]

const TYPE_LABELS: Record<string, string> = {
  register: '등록',
  edit: '수정',
  delete: '삭제',
}

export default function BusinessRequestsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [items, setItems] = useState<BusinessRequestItem[]>([])
  const [pagination, setPagination] = useState<PaginationMeta | null>(null)
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const [adminNote, setAdminNote] = useState('')

  const currentStatus = searchParams.get('status') ?? 'pending'
  const currentPage = Number(searchParams.get('page')) || 1

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const res = await getBusinessRequests({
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

  const handleProcess = async (id: string, action: 'approved' | 'rejected') => {
    const label = action === 'approved' ? '승인' : '거부'
    if (!confirm(`${label}하시겠습니까?`)) return

    try {
      await processBusinessRequest(id, {
        status: action,
        admin_note: adminNote || undefined,
      })
      setExpandedId(null)
      setAdminNote('')
      fetchData()
    } catch {
      alert('처리에 실패했습니다.')
    }
  }

  const toggleExpand = (id: string) => {
    if (expandedId === id) {
      setExpandedId(null)
      setAdminNote('')
    } else {
      setExpandedId(id)
      setAdminNote('')
    }
  }

  const statusBadge = (status: string) => {
    const colors: Record<string, string> = {
      pending: 'bg-yellow-100 text-yellow-700',
      approved: 'bg-green-100 text-green-700',
      rejected: 'bg-red-100 text-red-700',
    }
    const labels: Record<string, string> = {
      pending: '대기',
      approved: '승인',
      rejected: '거부',
    }
    return (
      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${colors[status] || 'bg-gray-100 text-gray-600'}`}>
        {labels[status] || status}
      </span>
    )
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">업체 요청 관리</h1>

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

      {/* List */}
      {loading ? (
        <p className="py-8 text-center text-gray-500">로딩 중...</p>
      ) : items.length === 0 ? (
        <p className="py-8 text-center text-gray-500">요청이 없습니다.</p>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div
              key={item.id}
              className="rounded-lg border border-gray-200 bg-white"
            >
              {/* Header */}
              <div
                className="flex cursor-pointer items-center justify-between p-4"
                onClick={() => toggleExpand(item.id)}
              >
                <div className="flex items-center gap-3">
                  <span className="rounded bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700">
                    {TYPE_LABELS[item.request_type] || item.request_type}
                  </span>
                  {statusBadge(item.status)}
                  <span className="font-medium text-gray-900">
                    {item.academy_name || item.request_data?.name as string || '(미정)'}
                  </span>
                </div>
                <div className="flex items-center gap-3 text-sm text-gray-500">
                  <span>{item.requester_name}</span>
                  <span>{new Date(item.created_at).toLocaleDateString('ko-KR')}</span>
                </div>
              </div>

              {/* Expanded Detail */}
              {expandedId === item.id && (
                <div className="border-t border-gray-100 p-4 space-y-3">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500">요청자</p>
                      <p className="text-gray-900">{item.requester_name}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">연락처</p>
                      <p className="text-gray-900">{item.requester_phone}</p>
                    </div>
                    {item.requester_email && (
                      <div>
                        <p className="text-gray-500">이메일</p>
                        <p className="text-gray-900">{item.requester_email}</p>
                      </div>
                    )}
                  </div>

                  {/* Request Data */}
                  <div>
                    <p className="mb-1 text-sm font-medium text-gray-600">요청 내용</p>
                    <div className="rounded bg-gray-50 p-3 text-sm">
                      {Object.entries(item.request_data).map(([key, value]) => (
                        <div key={key} className="flex gap-2">
                          <span className="font-medium text-gray-500">{key}:</span>
                          <span className="text-gray-900">{String(value)}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {item.request_reason && (
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">사유</p>
                      <p className="text-sm text-gray-900">{item.request_reason}</p>
                    </div>
                  )}

                  {item.admin_note && (
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">관리자 메모</p>
                      <p className="text-sm text-gray-900">{item.admin_note}</p>
                    </div>
                  )}

                  {/* Actions (only for pending) */}
                  {item.status === 'pending' && (
                    <div className="space-y-2 pt-2">
                      <textarea
                        value={adminNote}
                        onChange={(e) => setAdminNote(e.target.value)}
                        placeholder="관리자 메모 (선택)"
                        rows={2}
                        className="w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
                      />
                      <div className="flex gap-2">
                        <button
                          onClick={() => handleProcess(item.id, 'approved')}
                          className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
                        >
                          승인
                        </button>
                        <button
                          onClick={() => handleProcess(item.id, 'rejected')}
                          className="rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
                        >
                          거부
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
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
