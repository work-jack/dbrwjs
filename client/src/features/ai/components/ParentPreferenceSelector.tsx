interface ParentPreferenceSelectorProps {
  educationPriority: string | null
  preferredStyle: string | null
  budgetRange: string | null
  onPriorityChange: (value: string) => void
  onStyleChange: (value: string) => void
  onBudgetChange: (value: string) => void
  onSubmit: () => void
  isSubmitting: boolean
}

const PRIORITIES = [
  { value: '성적향상', emoji: '📈' },
  { value: '인성발달', emoji: '💝' },
  { value: '재능개발', emoji: '⭐' },
  { value: '체력증진', emoji: '💪' },
]

const STYLES = [
  { value: '소규모', emoji: '👥' },
  { value: '대규모', emoji: '🏫' },
  { value: '1:1', emoji: '👤' },
]

const BUDGETS = [
  { value: '월10만이하', label: '월 10만원 이하' },
  { value: '10~20만', label: '10~20만원' },
  { value: '20~30만', label: '20~30만원' },
  { value: '30만이상', label: '30만원 이상' },
]

export default function ParentPreferenceSelector({
  educationPriority,
  preferredStyle,
  budgetRange,
  onPriorityChange,
  onStyleChange,
  onBudgetChange,
  onSubmit,
  isSubmitting,
}: ParentPreferenceSelectorProps) {
  return (
    <div className="px-4 pt-2">
      <h2 className="text-lg font-bold text-gray-900">
        부모님의 교육 성향을 알려주세요
      </h2>
      <p className="mt-1 text-sm text-gray-500">
        더 현실적인 추천을 위해 선호도를 선택해주세요
      </p>

      {/* 교육 우선순위 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">
          교육 우선순위
        </p>
        <div className="grid grid-cols-2 gap-2">
          {PRIORITIES.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => onPriorityChange(item.value)}
              className={`flex items-center justify-center gap-2 rounded-xl border-2 px-4 py-3 text-sm font-medium transition-colors ${
                educationPriority === item.value
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 bg-white text-gray-700 active:border-blue-300 active:bg-blue-50'
              }`}
            >
              <span className="text-lg">{item.emoji}</span>
              {item.value}
            </button>
          ))}
        </div>
      </div>

      {/* 선호 학원 스타일 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">
          선호 학원 스타일
        </p>
        <div className="grid grid-cols-3 gap-2">
          {STYLES.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => onStyleChange(item.value)}
              className={`flex flex-col items-center gap-1 rounded-xl border-2 px-3 py-3 text-sm font-medium transition-colors ${
                preferredStyle === item.value
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 bg-white text-gray-700 active:border-blue-300 active:bg-blue-50'
              }`}
            >
              <span className="text-lg">{item.emoji}</span>
              {item.value}
            </button>
          ))}
        </div>
      </div>

      {/* 예산 범위 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">예산 범위</p>
        <div className="grid grid-cols-2 gap-2">
          {BUDGETS.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => onBudgetChange(item.value)}
              className={`rounded-xl border-2 px-4 py-3 text-sm font-medium transition-colors ${
                budgetRange === item.value
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 bg-white text-gray-700 active:border-blue-300 active:bg-blue-50'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      <button
        type="button"
        disabled={isSubmitting}
        onClick={onSubmit}
        className="mt-8 w-full rounded-xl bg-blue-500 py-3.5 text-base font-semibold text-white disabled:bg-gray-200 disabled:text-gray-400"
      >
        {isSubmitting ? 'AI 분석 중...' : '추천 받기'}
      </button>
    </div>
  )
}
