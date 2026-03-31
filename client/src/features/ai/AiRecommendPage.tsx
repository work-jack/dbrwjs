import { useCallback, useEffect, useState } from 'react'
import { useAuthStore } from '@/stores/authStore'
import { getRecommendation, submitSurvey } from '@/api/ai'
import LoginPromptSheet from '@/features/auth/components/LoginPromptSheet'
import ChildSelector from './components/ChildSelector'
import InterestSelector from './components/InterestSelector'
import ConcernSelector from './components/ConcernSelector'
import ResultView from './components/ResultView'
import Spinner from '@/shared/components/Spinner'
import type { Child } from '@/types/user'
import type { AiRecommendation } from '@/types/ai'

type Step = 1 | 2 | 3 | 4

export default function AiRecommendPage() {
  const { user, isAuthenticated } = useAuthStore()
  const [showLogin, setShowLogin] = useState(false)

  const [step, setStep] = useState<Step>(1)
  const [selectedChild, setSelectedChild] = useState<Child | null>(null)
  const [interests, setInterests] = useState<string[]>([])
  const [concerns, setConcerns] = useState<string[]>([])

  const [recommendation, setRecommendation] =
    useState<AiRecommendation | null>(null)
  const [recommendationMap, setRecommendationMap] = useState<
    Map<string, AiRecommendation>
  >(new Map())
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isLoadingResult, setIsLoadingResult] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const children = user?.children ?? []
  const childIds = children.map((c) => c.id).join(',')

  // Check which children already have recommendations
  useEffect(() => {
    if (!isAuthenticated || children.length === 0) return

    const checkRecommendations = async () => {
      const map = new Map<string, AiRecommendation>()
      for (const child of children) {
        try {
          const res = await getRecommendation(child.id)
          map.set(child.id, res.data)
        } catch {
          // No recommendation for this child
        }
      }
      setRecommendationMap(map)
    }

    void checkRecommendations()
  }, [isAuthenticated, childIds])

  const handleSelectChild = useCallback((child: Child) => {
    setSelectedChild(child)
    setInterests([])
    setConcerns([])
    setRecommendation(null)
    setError(null)
    setStep(2)
  }, [])

  const handleViewResult = useCallback(async (child: Child) => {
    setSelectedChild(child)
    setIsLoadingResult(true)
    setError(null)
    setStep(4)

    try {
      const res = await getRecommendation(child.id)
      setRecommendation(res.data)
    } catch {
      setError('추천 결과를 불러오지 못했습니다.')
    } finally {
      setIsLoadingResult(false)
    }
  }, [])

  const handleToggleInterest = useCallback((interest: string) => {
    setInterests((prev) =>
      prev.includes(interest)
        ? prev.filter((i) => i !== interest)
        : prev.length < 3
          ? [...prev, interest]
          : prev
    )
  }, [])

  const handleToggleConcern = useCallback((concern: string) => {
    setConcerns((prev) =>
      prev.includes(concern)
        ? prev.filter((c) => c !== concern)
        : prev.length < 3
          ? [...prev, concern]
          : prev
    )
  }, [])

  const handleSubmit = useCallback(async () => {
    if (!selectedChild) return
    setIsSubmitting(true)
    setError(null)
    setStep(4)

    try {
      const res = await submitSurvey({
        child_id: selectedChild.id,
        interests,
        concerns,
      })
      setRecommendation(res.data)
      setRecommendationMap((prev) => {
        const next = new Map(prev)
        next.set(selectedChild.id, res.data)
        return next
      })
    } catch (err: unknown) {
      const apiErr = err as { message?: string; status?: number }
      if (apiErr.status === 409) {
        // Cooldown active, fetch existing result
        try {
          const res = await getRecommendation(selectedChild.id)
          setRecommendation(res.data)
          setRecommendationMap((prev) => {
            const next = new Map(prev)
            next.set(selectedChild.id, res.data)
            return next
          })
        } catch {
          setError('추천 결과를 불러오지 못했습니다.')
        }
      } else {
        setError(apiErr.message ?? '추천을 받지 못했습니다. 다시 시도해주세요.')
      }
    } finally {
      setIsSubmitting(false)
    }
  }, [selectedChild, interests, concerns])

  const handleRetry = useCallback(() => {
    if (!selectedChild) return
    setInterests([])
    setConcerns([])
    setRecommendation(null)
    setError(null)
    setStep(2)
  }, [selectedChild])

  const handleBack = useCallback(() => {
    if (step === 2) {
      setStep(1)
    } else if (step === 3) {
      setStep(2)
    } else if (step === 4) {
      setStep(1)
      setSelectedChild(null)
      setInterests([])
      setConcerns([])
      setRecommendation(null)
      setError(null)
    }
  }, [step])

  // Login check
  if (!isAuthenticated) {
    return (
      <div className="flex flex-col items-center justify-center px-4 pt-20">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-blue-50">
          <svg
            className="h-10 w-10 text-blue-500"
            fill="currentColor"
            viewBox="0 0 24 24"
          >
            <path d="M12 2l2.09 6.26L20.18 10l-6.09 1.74L12 18l-2.09-6.26L3.82 10l6.09-1.74L12 2z" />
          </svg>
        </div>
        <h1 className="mt-4 text-xl font-bold text-gray-900">AI 맞춤 추천</h1>
        <p className="mt-2 text-center text-sm text-gray-500">
          로그인하고 우리 아이에게 딱 맞는
          <br />
          교육을 추천받아보세요
        </p>
        <button
          type="button"
          onClick={() => setShowLogin(true)}
          className="mt-6 rounded-xl bg-blue-500 px-8 py-3 text-sm font-semibold text-white active:bg-blue-600"
        >
          로그인하기
        </button>
        <LoginPromptSheet
          open={showLogin}
          onClose={() => setShowLogin(false)}
        />
      </div>
    )
  }

  return (
    <div className="pb-24">
      {/* Header */}
      <div className="sticky top-0 z-10 flex items-center gap-3 border-b border-gray-100 bg-white px-4 py-3">
        {step > 1 && (
          <button
            type="button"
            onClick={handleBack}
            className="flex h-9 w-9 items-center justify-center rounded-full active:bg-gray-100"
          >
            <svg
              className="h-5 w-5 text-gray-700"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 19l-7-7 7-7"
              />
            </svg>
          </button>
        )}
        <h1 className="text-base font-bold text-gray-900">AI 맞춤 추천</h1>
      </div>

      {/* Progress bar */}
      {step < 4 && (
        <div className="px-4 pt-4 pb-2">
          <div className="flex gap-1.5">
            {[1, 2, 3].map((s) => (
              <div
                key={s}
                className={`h-1 flex-1 rounded-full transition-colors ${
                  s <= step ? 'bg-blue-500' : 'bg-gray-200'
                }`}
              />
            ))}
          </div>
          <p className="mt-2 text-xs text-gray-400">
            {step === 1
              ? '자녀 선택'
              : step === 2
                ? '관심 분야'
                : '고민 / 목표'}
          </p>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="mx-4 mt-4 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-600">
          {error}
        </div>
      )}

      {/* Steps */}
      {step === 1 && (
        <ChildSelector
          children={children}
          recommendationMap={recommendationMap}
          onSelect={handleSelectChild}
          onViewResult={(child) => void handleViewResult(child)}
        />
      )}

      {step === 2 && (
        <InterestSelector
          selected={interests}
          onToggle={handleToggleInterest}
          onNext={() => setStep(3)}
        />
      )}

      {step === 3 && (
        <ConcernSelector
          selected={concerns}
          onToggle={handleToggleConcern}
          onSubmit={() => void handleSubmit()}
          isSubmitting={isSubmitting}
        />
      )}

      {step === 4 && (
        <>
          {(isSubmitting || isLoadingResult) && !recommendation ? (
            <div className="flex flex-col items-center justify-center pt-20">
              <Spinner className="h-10 w-10 text-blue-500" />
              <p className="mt-4 text-base font-semibold text-gray-700">
                AI가 분석 중이에요...
              </p>
              <p className="mt-1 text-sm text-gray-400">
                잠시만 기다려주세요
              </p>
            </div>
          ) : recommendation ? (
            <ResultView
              recommendation={recommendation}
              onBack={handleBack}
              onRetry={handleRetry}
            />
          ) : null}
        </>
      )}
    </div>
  )
}
