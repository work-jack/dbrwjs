interface InterestSelectorProps {
  selected: string[]
  onToggle: (interest: string) => void
  onNext: () => void
}

interface InterestGroup {
  label: string
  items: { value: string; emoji: string }[]
}

const INTEREST_GROUPS: InterestGroup[] = [
  {
    label: '학업',
    items: [
      { value: '수학', emoji: '🔢' },
      { value: '영어', emoji: '🔤' },
      { value: '국어', emoji: '📖' },
      { value: '과학', emoji: '🔬' },
    ],
  },
  {
    label: '예체능',
    items: [
      { value: '미술', emoji: '🎨' },
      { value: '음악', emoji: '🎵' },
      { value: '체육', emoji: '⚽' },
      { value: '댄스', emoji: '💃' },
    ],
  },
  {
    label: '발달',
    items: [
      { value: '언어발달', emoji: '🗣️' },
      { value: '감각통합', emoji: '🧩' },
      { value: '사회성', emoji: '🤝' },
    ],
  },
  {
    label: '기술',
    items: [
      { value: '코딩', emoji: '💻' },
      { value: '로봇', emoji: '🤖' },
    ],
  },
]

export default function InterestSelector({
  selected,
  onToggle,
  onNext,
}: InterestSelectorProps) {
  const isMaxSelected = selected.length >= 3

  return (
    <div className="px-4 pt-2">
      <h2 className="text-lg font-bold text-gray-900">
        관심 분야를 선택해주세요
      </h2>
      <p className="mt-1 text-sm text-gray-500">
        최대 3개까지 선택할 수 있어요 ({selected.length}/3)
      </p>

      <div className="mt-6 flex flex-col gap-6">
        {INTEREST_GROUPS.map((group) => (
          <div key={group.label}>
            <p className="mb-2 text-sm font-semibold text-gray-600">
              {group.label}
            </p>
            <div className="grid grid-cols-2 gap-2">
              {group.items.map((item) => {
                const isSelected = selected.includes(item.value)
                const isDisabled = isMaxSelected && !isSelected

                return (
                  <button
                    key={item.value}
                    type="button"
                    disabled={isDisabled}
                    onClick={() => onToggle(item.value)}
                    className={`flex items-center gap-2 rounded-xl border-2 px-4 py-3 text-left text-sm font-medium transition-colors ${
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
          </div>
        ))}
      </div>

      <button
        type="button"
        disabled={selected.length === 0}
        onClick={onNext}
        className="mt-8 w-full rounded-xl bg-blue-500 py-3.5 text-base font-semibold text-white disabled:bg-gray-200 disabled:text-gray-400"
      >
        다음
      </button>
    </div>
  )
}
