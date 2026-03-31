import { useEffect, useState, useCallback } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import {
  getAdminAcademies,
  deleteAcademy,
  updateAcademy,
  type AdminAcademyItem,
} from '@/api/admin'
import type { PaginationMeta } from '@/types/api'

const STATUS_TABS = [
  { value: '', label: '전체' },
  { value: 'active', label: '활성' },
  { value: 'pending', label: '대기' },
  { value: 'hidden', label: '숨김' },
]

export default function AcademyManagePage() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [items, setItems] = useState<AdminAcademyItem[]>([])
  const [pagination, setPagination] = useState<PaginationMeta | null>(null)
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState(searchParams.get('q') || '')

  const currentStatus = searchParams.get('status') || ''
  const currentPage = Number(searchParams.get('page')) || 1

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const res = await getAdminAcademies({
        q: searchParams.get('q') || undefined,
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

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    const params = new URLSearchParams(searchParams)
    if (search) params.set('q', search)
    else params.delete('q')
    params.set('page', '1')
    setSearchParams(params)
  }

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

  const handleStatusChange = async (id: string, newStatus: string) => {
    if (!confirm(`상태를 "${newStatus}"로 변경하시겠습니까?`)) return
    try {
      await updateAcademy(id, { status: newStatus })
      fetchData()
    } catch {
      alert('상태 변경에 실패했습니다.')
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('정말 삭제하시겠습니까? (소프트 삭제)')) return
    try {
      await deleteAcademy(id)
      fetchData()
    } catch {
      alert('삭제에 실패했습니다.')
    }
  }

  const statusBadge = (status: string) => {
    const colors: Record<string, string> = {
      active: 'bg-green-100 text-green-700',
      pending: 'bg-yellow-100 text-yellow-700',
      hidden: 'bg-gray-100 text-gray-600',
    }
    return (
      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${colors[status] || 'bg-gray-100 text-gray-600'}`}>
        {status}
      </span>
    )
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">교육기관 관리</h1>
        <button
          onClick={() => navigate('/admin/academies/new')}
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          등록
        </button>
      </div>

      {/* Search */}
      <form onSubmit={handleSearch} className="flex gap-2">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="교육기관명 검색"
          className="flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-lg bg-gray-800 px-4 py-2 text-sm font-medium text-white hover:bg-gray-900"
        >
          검색
        </button>
      </form>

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
        <p className="py-8 text-center text-gray-500">교육기관이 없습니다.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-3 py-2 font-medium text-gray-600">이름</th>
                <th className="px-3 py-2 font-medium text-gray-600">주소</th>
                <th className="px-3 py-2 font-medium text-gray-600">상태</th>
                <th className="px-3 py-2 font-medium text-gray-600">평점</th>
                <th className="px-3 py-2 font-medium text-gray-600">리뷰수</th>
                <th className="px-3 py-2 font-medium text-gray-600">출처</th>
                <th className="px-3 py-2 font-medium text-gray-600">신뢰도</th>
                <th className="px-3 py-2 font-medium text-gray-600">관리</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((item) => (
                <tr
                  key={item.id}
                  className="cursor-pointer hover:bg-gray-50"
                  onClick={() => navigate(`/admin/academies/${item.id}/edit`)}
                >
                  <td className="max-w-[200px] truncate px-3 py-2 font-medium text-gray-900">
                    {item.name}
                  </td>
                  <td className="max-w-[200px] truncate px-3 py-2 text-gray-600">
                    {item.address}
                  </td>
                  <td className="px-3 py-2">{statusBadge(item.status)}</td>
                  <td className="px-3 py-2 text-gray-600">{item.rating_avg}</td>
                  <td className="px-3 py-2 text-gray-600">{item.review_count}</td>
                  <td className="px-3 py-2 text-gray-600">{item.source}</td>
                  <td className="px-3 py-2 text-gray-600">{item.trust_score}</td>
                  <td className="px-3 py-2" onClick={(e) => e.stopPropagation()}>
                    <div className="flex gap-1">
                      {item.status !== 'active' && (
                        <button
                          onClick={() => handleStatusChange(item.id, 'active')}
                          className="rounded bg-green-100 px-2 py-1 text-xs text-green-700 hover:bg-green-200"
                        >
                          활성
                        </button>
                      )}
                      {item.status !== 'hidden' && (
                        <button
                          onClick={() => handleStatusChange(item.id, 'hidden')}
                          className="rounded bg-gray-100 px-2 py-1 text-xs text-gray-600 hover:bg-gray-200"
                        >
                          숨김
                        </button>
                      )}
                      <button
                        onClick={() => handleDelete(item.id)}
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
