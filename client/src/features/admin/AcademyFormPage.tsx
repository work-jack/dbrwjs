import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { getAcademyDetail, updateAcademy, type AdminAcademyDetail } from '@/api/admin'

export default function AcademyFormPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const isEdit = !!id

  const [loading, setLoading] = useState(isEdit)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    name: '',
    description: '',
    address: '',
    address_detail: '',
    phone: '',
    website: '',
    operating_hours: '',
    target_ages: '',
    capacity: '',
    cost_info: '',
    monthly_cost_min: '',
    monthly_cost_max: '',
    status: 'active',
    latitude: '',
    longitude: '',
    thumbnail_url: '',
  })

  useEffect(() => {
    if (!isEdit || !id) return

    getAcademyDetail(id)
      .then((res) => {
        const d = res.data
        setForm({
          name: d.name || '',
          description: d.description || '',
          address: d.address || '',
          address_detail: d.address_detail || '',
          phone: d.phone || '',
          website: d.website || '',
          operating_hours: d.operating_hours || '',
          target_ages: d.target_ages || '',
          capacity: d.capacity || '',
          cost_info: d.cost_info || '',
          monthly_cost_min: d.monthly_cost_min != null ? String(d.monthly_cost_min) : '',
          monthly_cost_max: d.monthly_cost_max != null ? String(d.monthly_cost_max) : '',
          status: d.status,
          latitude: String(d.latitude),
          longitude: String(d.longitude),
          thumbnail_url: d.thumbnail_url || '',
        })
      })
      .catch(() => setError('데이터를 불러올 수 없습니다.'))
      .finally(() => setLoading(false))
  }, [id, isEdit])

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!isEdit || !id) return

    setSaving(true)
    setError('')

    try {
      const data: Partial<AdminAcademyDetail> = {
        name: form.name,
        description: form.description || null,
        address: form.address,
        address_detail: form.address_detail || null,
        phone: form.phone || null,
        website: form.website || null,
        operating_hours: form.operating_hours || null,
        target_ages: form.target_ages || null,
        capacity: form.capacity || null,
        cost_info: form.cost_info || null,
        monthly_cost_min: form.monthly_cost_min ? Number(form.monthly_cost_min) : null,
        monthly_cost_max: form.monthly_cost_max ? Number(form.monthly_cost_max) : null,
        status: form.status,
        latitude: Number(form.latitude),
        longitude: Number(form.longitude),
      }
      await updateAcademy(id, data)
      navigate('/admin/academies')
    } catch (err: unknown) {
      const apiErr = err as { message?: string }
      setError(apiErr.message || '저장에 실패했습니다.')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return <p className="py-8 text-center text-gray-500">로딩 중...</p>
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">
          교육기관 {isEdit ? '수정' : '등록'}
        </h1>
        <button
          onClick={() => navigate('/admin/academies')}
          className="text-sm text-gray-500 hover:text-gray-700"
        >
          목록으로
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
        {/* Name */}
        <div>
          <label className="block text-sm font-medium text-gray-700">이름 *</label>
          <input
            name="name"
            value={form.name}
            onChange={handleChange}
            required
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          />
        </div>

        {/* Description */}
        <div>
          <label className="block text-sm font-medium text-gray-700">설명</label>
          <textarea
            name="description"
            value={form.description}
            onChange={handleChange}
            rows={3}
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          />
        </div>

        {/* Address */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">주소 *</label>
            <input
              name="address"
              value={form.address}
              onChange={handleChange}
              required
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">상세주소</label>
            <input
              name="address_detail"
              value={form.address_detail}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Contact */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">전화번호</label>
            <input
              name="phone"
              value={form.phone}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">웹사이트</label>
            <input
              name="website"
              value={form.website}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Operations */}
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">운영시간</label>
            <input
              name="operating_hours"
              value={form.operating_hours}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">대상 연령</label>
            <input
              name="target_ages"
              value={form.target_ages}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">정원</label>
            <input
              name="capacity"
              value={form.capacity}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Cost */}
        <div>
          <label className="block text-sm font-medium text-gray-700">비용 정보</label>
          <input
            name="cost_info"
            value={form.cost_info}
            onChange={handleChange}
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">월 최소 비용 (원)</label>
            <input
              name="monthly_cost_min"
              type="number"
              value={form.monthly_cost_min}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">월 최대 비용 (원)</label>
            <input
              name="monthly_cost_max"
              type="number"
              value={form.monthly_cost_max}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Location */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">위도</label>
            <input
              name="latitude"
              type="number"
              step="any"
              value={form.latitude}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">경도</label>
            <input
              name="longitude"
              type="number"
              step="any"
              value={form.longitude}
              onChange={handleChange}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Status */}
        <div>
          <label className="block text-sm font-medium text-gray-700">상태</label>
          <select
            name="status"
            value={form.status}
            onChange={handleChange}
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          >
            <option value="active">활성</option>
            <option value="pending">대기</option>
            <option value="hidden">숨김</option>
          </select>
        </div>

        {/* Thumbnail URL */}
        <div>
          <label className="block text-sm font-medium text-gray-700">대표 이미지 URL</label>
          <input
            name="thumbnail_url"
            value={form.thumbnail_url}
            onChange={handleChange}
            placeholder="https://example.com/image.jpg"
            className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
          />
          {form.thumbnail_url && (
            <img src={form.thumbnail_url} alt="미리보기" className="mt-2 h-24 rounded-lg object-cover" onError={(e) => (e.currentTarget.style.display = 'none')} />
          )}
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <div className="flex gap-3 pt-2">
          <button
            type="submit"
            disabled={saving}
            className="rounded-lg bg-blue-600 px-6 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {saving ? '저장 중...' : '저장'}
          </button>
          <button
            type="button"
            onClick={() => navigate('/admin/academies')}
            className="rounded-lg border border-gray-300 px-6 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            취소
          </button>
        </div>
      </form>
    </div>
  )
}
