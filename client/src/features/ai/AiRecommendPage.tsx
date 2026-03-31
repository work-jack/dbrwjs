import { useCallback, useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useAuthStore } from '@/stores/authStore'
import { getRecommendation, submitSurvey } from '@/api/ai'
import { getMyChildren } from '@/api/users'
import LoginPromptSheet from '@/features/auth/components/LoginPromptSheet'
import ChildSelector from './components/ChildSelector'
import PersonalitySelector from './components/PersonalitySelector'
import InterestSelector from './components/InterestSelector'
import ConcernSelector from './components/ConcernSelector'
import ParentPreferenceSelector from './components/ParentPreferenceSelector'
import ResultView from './components/ResultView'
import Spinner from '@/shared/components/Spinner'
import type { Child } from '@/types/user'
import type { AiRecommendation } from '@/types/ai'

type Step = 1 | 2 | 3 | 4 | 5 | 6

export default function AiRecommendPage() {
  const { user, isAuthenticated } = useAuthStore()
  const [showLogin, setShowLogin] = useState(false)

  const [step, setStep] = useState<Step>(1)
  const [selectedChild, setSelectedChild] = useState<Child | null>(null)

  // Step 2: 아이 성향
  const [childGender, setChildGender] = useState<string | null>(null)
  const [childPersonality, setChildPersonality] = useState<string[]>([])
  const [learningStyle, setLearningStyle] = useState<string | null>(null)

  // Step 3: 관심 분야
  const [interests, setInterests] = useState<string[]>([])

  // Step 4: 고민/목표
  const [concerns, setConcerns] = useState<string[]>([])

  // Step 5: 부모 성향
  const [educationPriority, setEducationPriority] = useState<string | null>(
    null
  )
  const [preferredStyle, setPreferredStyle] = useState<string | null>(null)
  const [budgetRange, setBudgetRange] = useState<string | null>(null)

  const [recommendation, setRecommendation] =
    useState<AiRecommendation | null>(null)
  const [recommendationMap, setRecommendationMap] = useState<
    Map<string, AiRecommendation>
  >(new Map())
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isLoadingResult, setIsLoadingResult] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // 자녀 목록을 API에서 직접 가져옴 (user 객체에 children이 없을 수 있음)
  const { data: childrenData } = useQuery({
    queryKey: ['myChildren'],
    queryFn: getMyChildren,
    enabled: isAuthenticated,
  })
  const rawChildren = childrenData?.data
  const children: Child[] = Array.isArray(rawChildren)
    ? rawChildren
    : ((rawChildren as any)?.items ?? [])
  const childIds = children.map((c: Child) => c.id).join(',')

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

  const resetState = useCallback(() => {
    setChildGender(null)
    setChildPersonality([])
    setLearningStyle(null)
    setInterests([])
    setConcerns([])
    setEducationPriority(null)
    setPreferredStyle(null)
    setBudgetRange(null)
    setRecommendation(null)
    setError(null)
  }, [])

  const handleSelectChild = useCallback(
    (child: Child) => {
      setSelectedChild(child)
      resetState()
      setStep(2)
    },
    [resetState]
  )

  const handleViewResult = useCallback(async (child: Child) => {
    setSelectedChild(child)
    setIsLoadingResult(true)
    setError(null)
    setStep(6)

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

  const handleTogglePersonality = useCallback((value: string) => {
    setChildPersonality((prev) =>
      prev.includes(value)
        ? prev.filter((p) => p !== value)
        : prev.length < 2
          ? [...prev, value]
          : prev
    )
  }, [])

  const handleSubmit = useCallback(async () => {
    if (!selectedChild) return
    setIsSubmitting(true)
    setError(null)
    setStep(6)

    try {
      const res = await submitSurvey({
        child_id: selectedChild.id,
        child_gender: childGender ?? undefined,
        child_personality: childPersonality,
        learning_style: learningStyle ?? undefined,
        interests,
        concerns,
        education_priority: educationPriority ?? undefined,
        preferred_style: preferredStyle ?? undefined,
        budget_range: budgetRange ?? undefined,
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
  }, [
    selectedChild,
    childGender,
    childPersonality,
    learningStyle,
    interests,
    concerns,
    educationPriority,
    preferredStyle,
    budgetRange,
  ])

  const handleRetry = useCallback(() => {
    if (!selectedChild) return
    resetState()
    setStep(2)
  }, [selectedChild, resetState])

  const handleBack = useCallback(() => {
    if (step === 2) {
      setStep(1)
    } else if (step === 3) {
      setStep(2)
    } else if (step === 4) {
      setStep(3)
    } else if (step === 5) {
      setStep(4)
    } else if (step === 6) {
      setStep(1)
      setSelectedChild(null)
      resetState()
    }
  }, [step, resetState])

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

  const STEP_LABELS = [
    '자녀 선택',
    '아이 성향',
    '관심 분야',
    '고민 / 목표',
    '부모 성향',
  ]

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

      {/* Progress bar - show for steps 1-5 */}
      {step < 6 && (
        <div className="px-4 pt-4 pb-2">
          <div className="flex gap-1.5">
            {[1, 2, 3, 4, 5].map((s) => (
              <div
                key={s}
                className={`h-1 flex-1 rounded-full transition-colors ${
                  s <= step ? 'bg-blue-500' : 'bg-gray-200'
                }`}
              />
            ))}
          </div>
          <p className="mt-2 text-xs text-gray-400">
            {STEP_LABELS[step - 1]}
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
        <PersonalitySelector
          gender={childGender}
          personality={childPersonality}
          learningStyle={learningStyle}
          onGenderChange={setChildGender}
          onPersonalityToggle={handleTogglePersonality}
          onLearningStyleChange={setLearningStyle}
          onNext={() => setStep(3)}
        />
      )}

      {step === 3 && (
        <InterestSelector
          selected={interests}
          onToggle={handleToggleInterest}
          onNext={() => setStep(4)}
        />
      )}

      {step === 4 && (
        <ConcernSelector
          selected={concerns}
          onToggle={handleToggleConcern}
          onSubmit={() => setStep(5)}
          isSubmitting={false}
        />
      )}

      {step === 5 && (
        <ParentPreferenceSelector
          educationPriority={educationPriority}
          preferredStyle={preferredStyle}
          budgetRange={budgetRange}
          onPriorityChange={setEducationPriority}
          onStyleChange={setPreferredStyle}
          onBudgetChange={setBudgetRange}
          onSubmit={() => void handleSubmit()}
          isSubmitting={isSubmitting}
        />
      )}

      {step === 6 && (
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
