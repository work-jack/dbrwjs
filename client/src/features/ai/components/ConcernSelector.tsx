interface ConcernSelectorProps {
  selected: string[]
  onToggle: (concern: string) => void
  onSubmit: () => void
  isSubmitting: boolean
}

const CONCERNS = [
  { value: '집중력이 부족해요', emoji: '🎯' },
  { value: '또래보다 발달이 느려요', emoji: '🌱' },
  { value: '자신감을 키워주고 싶어요', emoji: '💪' },
  { value: '학교 성적을 올리고 싶어요', emoji: '📈' },
  { value: '특기를 만들어주고 싶어요', emoji: '⭐' },
  { value: '친구 관계가 걱정돼요', emoji: '👫' },
  { value: '체력이 약해요', emoji: '🏃' },
  { value: '창의성을 키워주고 싶어요', emoji: '💡' },
  { value: '입시 준비가 필요해요', emoji: '🎓' },
  { value: '자기주도 학습 습관이 필요해요', emoji: '📚' },
]

export default function ConcernSelector({
  selected,
  onToggle,
  onSubmit,
  isSubmitting,
}: ConcernSelectorProps) {
  const isMaxSelected = selected.length >= 3

  return (
    <div className="px-4 pt-2">
      <h2 className="text-lg font-bold text-gray-900">
        고민이나 목표를 선택해주세요
      </h2>
      <p className="mt-1 text-sm text-gray-500">
        최대 3개까지 선택할 수 있어요 ({selected.length}/3)
      </p>

      <div className="mt-6 flex flex-col gap-2">
        {CONCERNS.map((item) => {
          const isSelected = selected.includes(item.value)
          const isDisabled = isMaxSelected && !isSelected

          return (
            <button
              key={item.value}
              type="button"
              disabled={isDisabled}
              onClick={() => onToggle(item.value)}
              className={`flex items-center gap-3 rounded-xl border-2 px-4 py-3.5 text-left text-sm font-medium transition-colors ${
                isSelected
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : isDisabled
                    ? 'border-gray-100 bg-gray-50 text-gray-300'
                    : 'border-gray-200 bg-white text-gray-700 active:border-blue-300 active:bg-blue-50'
              }`}
            >
              <span className="text-lg">{item.emoji}</span>
              {item.value}
            </button>
          )
        })}
      </div>

      <button
        type="button"
        disabled={selected.length === 0 || isSubmitting}
        onClick={onSubmit}
        className="mt-8 w-full rounded-xl bg-blue-500 py-3.5 text-base font-semibold text-white disabled:bg-gray-200 disabled:text-gray-400"
      >
        {isSubmitting ? 'AI 분석 중...' : 'AI 추천받기'}
      </button>
    </div>
  )
}
