import { useEffect, useState, useCallback } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  getOwnerClaims,
  processOwnerClaim,
  type OwnerClaimItem,
} from '@/api/admin'
import type { PaginationMeta } from '@/types/api'

export default function OwnerClaimsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [items, setItems] = useState<OwnerClaimItem[]>([])
  const [pagination, setPagination] = useState<PaginationMeta | null>(null)
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const [adminNote, setAdminNote] = useState('')

  const currentPage = Number(searchParams.get('page')) || 1

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const res = await getOwnerClaims({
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
  }, [currentPage])

  useEffect(() => {
    fetchData()
  }, [fetchData])

  const handlePageChange = (page: number) => {
    const params = new URLSearchParams(searchParams)
    params.set('page', String(page))
    setSearchParams(params)
  }

  const handleProcess = async (id: string, action: 'approve' | 'reject') => {
    const label = action === 'approve' ? '승인' : '거부'
    if (!confirm(`${label}하시겠습니까?`)) return

    try {
      await processOwnerClaim(id, {
        action,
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

  const statusBadge = (verified: boolean) => {
    if (verified) {
      return (
        <span className="rounded-full bg-green-100 px-2 py-0.5 text-xs font-medium text-green-700">
          승인
        </span>
      )
    }
    return (
      <span className="rounded-full bg-yellow-100 px-2 py-0.5 text-xs font-medium text-yellow-700">
        대기
      </span>
    )
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">원장 인증 관리</h1>

      {loading ? (
        <p className="py-8 text-center text-gray-500">로딩 중...</p>
      ) : items.length === 0 ? (
        <p className="py-8 text-center text-gray-500">인증 요청이 없습니다.</p>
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
                  {statusBadge(item.verified)}
                  <span className="font-medium text-gray-900">
                    {item.academy_name || '(학원명 없음)'}
                  </span>
                </div>
                <div className="flex items-center gap-3 text-sm text-gray-500">
                  <span>{item.contact_name}</span>
                  <span>
                    {new Date(item.created_at).toLocaleDateString('ko-KR')}
                  </span>
                </div>
              </div>

              {/* Expanded Detail */}
              {expandedId === item.id && (
                <div className="space-y-3 border-t border-gray-100 p-4">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500">담당자</p>
                      <p className="text-gray-900">{item.contact_name}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">연락처</p>
                      <p className="text-gray-900">{item.contact_phone}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">신청자 (유저)</p>
                      <p className="text-gray-900">
                        {item.user_nickname || item.user_id}
                      </p>
                    </div>
                  </div>

                  {/* Business Registration */}
                  {item.business_registration_url && (
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">
                        사업자등록증
                      </p>
                      <a
                        href={item.business_registration_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-sm text-blue-600 underline hover:text-blue-800"
                      >
                        이미지 확인하기
                      </a>
                    </div>
                  )}

                  {item.admin_note && (
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">
                        관리자 메모
                      </p>
                      <p className="text-sm text-gray-900">{item.admin_note}</p>
                    </div>
                  )}

                  {/* Actions (only for pending) */}
                  {!item.verified && (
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
                          onClick={() => handleProcess(item.id, 'approve')}
                          className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
                        >
                          승인
                        </button>
                        <button
                          onClick={() => handleProcess(item.id, 'reject')}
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
