import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'
import {
  getMyChildren,
  addChild,
  updateChild,
  deleteChild,
} from '@/api/users'
import { useAuthStore } from '@/stores/authStore'
import Spinner from '@/shared/components/Spinner'
import { showToast } from '@/shared/components/Toast'
import type { Child } from '@/types/user'

const MAX_CHILDREN = 5
const CURRENT_YEAR = new Date().getFullYear()

const GRADE_OPTIONS = [
  '',
  '영아',
  '유아',
  '초등1',
  '초등2',
  '초등3',
  '초등4',
  '초등5',
  '초등6',
  '중1',
  '중2',
  '중3',
  '고1',
  '고2',
  '고3',
  'N수생',
  '대학생',
] as const

interface ChildFormState {
  id: string
  nickname: string
  birth_year: number
  grade: string
  isNew: boolean
  isEditing: boolean
}

function toFormState(child: Child, isNew = false): ChildFormState {
  return {
    id: child.id,
    nickname: child.nickname ?? '',
    birth_year: child.birth_year,
    grade: child.grade ?? '',
    isNew,
    isEditing: isNew,
  }
}

export default function ChildProfilePage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const setUser = useAuthStore((s) => s.setUser)
  const user = useAuthStore((s) => s.user)

  const { data, isLoading } = useQuery({
    queryKey: ['myChildren'],
    queryFn: getMyChildren,
  })

  const [children, setChildren] = useState<ChildFormState[]>([])
  const [deleteConfirmId, setDeleteConfirmId] = useState<string | null>(null)

  useEffect(() => {
    if (data?.data) {
      setChildren(data.data.map((c) => toFormState(c)))
    }
  }, [data])

  const addMutation = useMutation({
    mutationFn: (child: ChildFormState) =>
      addChild({
        nickname: child.nickname || null,
        birth_year: child.birth_year,
        grade: child.grade || null,
      }),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['myChildren'] })
      // Update user store with new child
      if (user) {
        setUser({ ...user, children: [...user.children, res.data] })
      }
      showToast('자녀 정보가 추가되었습니다', 'success')
    },
    onError: () => {
      showToast('자녀 정보 추가에 실패했습니다', 'error')
    },
  })

  const updateMutation = useMutation({
    mutationFn: (child: ChildFormState) =>
      updateChild(child.id, {
        nickname: child.nickname || null,
        birth_year: child.birth_year,
        grade: child.grade || null,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['myChildren'] })
      showToast('자녀 정보가 수정되었습니다', 'success')
    },
    onError: () => {
      showToast('자녀 정보 수정에 실패했습니다', 'error')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: deleteChild,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['myChildren'] })
      showToast('자녀 정보가 삭제되었습니다', 'success')
    },
    onError: () => {
      showToast('자녀 정보 삭제에 실패했습니다', 'error')
    },
  })

  const handleAddChild = () => {
    if (children.length >= MAX_CHILDREN) {
      showToast(`최대 ${MAX_CHILDREN}명까지 등록 가능합니다`, 'info')
      return
    }
    const tempId = `temp-${Date.now()}`
    setChildren((prev) => [
      ...prev,
      {
        id: tempId,
        nickname: '',
        birth_year: CURRENT_YEAR - 7,
        grade: '',
        isNew: true,
        isEditing: true,
      },
    ])
  }

  const handleUpdate = (id: string, updates: Partial<ChildFormState>) => {
    setChildren((prev) =>
      prev.map((c) => (c.id === id ? { ...c, ...updates } : c))
    )
  }

  const handleSave = (child: ChildFormState) => {
    if (child.isNew) {
      addMutation.mutate(child)
      // Remove temp, will be re-added from API
      setChildren((prev) => prev.filter((c) => c.id !== child.id))
    } else {
      updateMutation.mutate(child)
      handleUpdate(child.id, { isEditing: false })
    }
  }

  const handleDelete = (id: string) => {
    const child = children.find((c) => c.id === id)
    if (child?.isNew) {
      setChildren((prev) => prev.filter((c) => c.id !== id))
    } else {
      deleteMutation.mutate(id)
      setChildren((prev) => prev.filter((c) => c.id !== id))
    }
    setDeleteConfirmId(null)
  }

  const handleCancel = (child: ChildFormState) => {
    if (child.isNew) {
      setChildren((prev) => prev.filter((c) => c.id !== child.id))
    } else {
      // Reset to original data
      const original = data?.data.find((c) => c.id === child.id)
      if (original) {
        setChildren((prev) =>
          prev.map((c) => (c.id === child.id ? toFormState(original) : c))
        )
      }
    }
  }

  const isBusy =
    addMutation.isPending ||
    updateMutation.isPending ||
    deleteMutation.isPending

  return (
    <div className="flex min-h-dvh flex-col pb-20">
      {/* Header */}
      <div className="sticky top-0 z-10 flex min-h-[48px] items-center border-b border-gray-100 bg-white px-4">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="flex min-h-[44px] items-center gap-1"
        >
          <svg
            className="h-5 w-5 text-gray-700"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            strokeWidth={2}
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M15.75 19.5L8.25 12l7.5-7.5"
            />
          </svg>
          <span className="text-sm text-gray-700">뒤로</span>
        </button>
        <h1 className="flex-1 text-center text-base font-bold text-gray-900 pr-10">
          자녀 정보 설정
        </h1>
      </div>

      {isLoading && (
        <div className="flex flex-1 items-center justify-center">
          <Spinner className="h-8 w-8" />
        </div>
      )}

      {!isLoading && (
        <div className="flex-1 px-4 pt-5">
          {/* Children List */}
          <div className="flex flex-col gap-4">
            {children.map((child, index) => (
              <div
                key={child.id}
                className="rounded-xl border border-gray-200 p-4"
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-gray-900">
                    자녀 {index + 1}
                    {child.nickname ? ` (${child.nickname})` : ''}
                  </span>
                  <div className="flex gap-2">
                    {!child.isEditing && (
                      <button
                        type="button"
                        onClick={() =>
                          handleUpdate(child.id, { isEditing: true })
                        }
                        className="min-h-[32px] rounded-lg border border-gray-200 px-3 text-xs text-gray-600 active:bg-gray-50"
                      >
                        수정
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => setDeleteConfirmId(child.id)}
                      className="min-h-[32px] rounded-lg border border-red-200 px-3 text-xs text-red-500 active:bg-red-50"
                    >
                      삭제
                    </button>
                  </div>
                </div>

                {child.isEditing ? (
                  <div className="mt-3 flex flex-col gap-3">
                    <div>
                      <label className="text-xs text-gray-500">
                        별명 (선택)
                      </label>
                      <input
                        type="text"
                        value={child.nickname}
                        onChange={(e) =>
                          handleUpdate(child.id, {
                            nickname: e.target.value,
                          })
                        }
                        placeholder="별명"
                        className="mt-1 w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-900 focus:border-blue-400 focus:outline-none"
                      />
                    </div>
                    <div>
                      <label className="text-xs text-gray-500">
                        출생연도
                      </label>
                      <select
                        value={child.birth_year}
                        onChange={(e) =>
                          handleUpdate(child.id, {
                            birth_year: Number(e.target.value),
                          })
                        }
                        className="mt-1 w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-900 focus:border-blue-400 focus:outline-none"
                      >
                        {Array.from({ length: 20 }, (_, i) => {
                          const year = CURRENT_YEAR - i
                          return (
                            <option key={year} value={year}>
                              {year}년 (만 {i}세)
                            </option>
                          )
                        })}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-gray-500">
                        학년 (선택)
                      </label>
                      <select
                        value={child.grade}
                        onChange={(e) =>
                          handleUpdate(child.id, {
                            grade: e.target.value,
                          })
                        }
                        className="mt-1 w-full rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-900 focus:border-blue-400 focus:outline-none"
                      >
                        {GRADE_OPTIONS.map((g) => (
                          <option key={g} value={g}>
                            {g || '선택 안 함'}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div className="flex gap-2">
                      <button
                        type="button"
                        onClick={() => handleCancel(child)}
                        className="flex min-h-[40px] flex-1 items-center justify-center rounded-lg border border-gray-200 text-sm text-gray-600 active:bg-gray-50"
                      >
                        취소
                      </button>
                      <button
                        type="button"
                        onClick={() => handleSave(child)}
                        disabled={isBusy}
                        className="flex min-h-[40px] flex-1 items-center justify-center rounded-lg bg-blue-500 text-sm font-medium text-white active:bg-blue-600 disabled:bg-gray-300"
                      >
                        {isBusy ? '저장 중...' : '저장'}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="mt-2 flex gap-3 text-sm text-gray-600">
                    <span>{child.birth_year}년생</span>
                    <span>
                      만 {CURRENT_YEAR - child.birth_year}세
                    </span>
                    {child.grade && <span>{child.grade}</span>}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Add Child Button */}
          {children.length < MAX_CHILDREN && (
            <button
              type="button"
              onClick={handleAddChild}
              className="mt-4 flex min-h-[44px] w-full items-center justify-center gap-1 rounded-xl border border-dashed border-gray-300 text-sm font-medium text-gray-500 active:bg-gray-50"
            >
              <span className="text-lg">+</span>
              자녀 추가
            </button>
          )}

          {/* Privacy Notice */}
          <div className="mt-6 rounded-xl bg-gray-50 px-4 py-3">
            <p className="text-xs leading-relaxed text-gray-400">
              입력하신 자녀 정보는 검색 필터 기본값 설정에만 사용됩니다.
              다른 용도로 활용되지 않으며, 마이페이지에서 언제든 수정하거나
              삭제할 수 있습니다.
            </p>
          </div>
        </div>
      )}

      {/* Delete Confirm Dialog */}
      {deleteConfirmId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-6">
          <div className="w-full max-w-[320px] rounded-2xl bg-white p-6">
            <h3 className="text-base font-bold text-gray-900">
              자녀 정보 삭제
            </h3>
            <p className="mt-2 text-sm text-gray-600">
              정말 삭제하시겠습니까?
            </p>
            <div className="mt-5 flex gap-2">
              <button
                type="button"
                onClick={() => setDeleteConfirmId(null)}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
              >
                취소
              </button>
              <button
                type="button"
                onClick={() => handleDelete(deleteConfirmId)}
                className="flex min-h-[44px] flex-1 items-center justify-center rounded-xl bg-red-500 text-sm font-semibold text-white active:bg-red-600"
              >
                삭제
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
