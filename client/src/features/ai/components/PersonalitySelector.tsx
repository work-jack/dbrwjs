interface PersonalitySelectorProps {
  gender: string | null
  personality: string[]
  learningStyle: string | null
  onGenderChange: (gender: string) => void
  onPersonalityToggle: (value: string) => void
  onLearningStyleChange: (style: string) => void
  onNext: () => void
}

const GENDERS = [
  { value: '남', emoji: '👦' },
  { value: '여', emoji: '👧' },
]

const PERSONALITIES = [
  { value: '활발한편', emoji: '🏃' },
  { value: '차분한편', emoji: '🧘' },
  { value: '내성적', emoji: '🤫' },
  { value: '외향적', emoji: '🗣️' },
  { value: '호기심많은', emoji: '🔍' },
  { value: '꼼꼼한', emoji: '✏️' },
]

const LEARNING_STYLES = [
  { value: '혼자하는걸좋아함', label: '혼자 하는 걸 좋아해요', emoji: '🧑' },
  { value: '친구와함께', label: '친구와 함께 하는 걸 좋아해요', emoji: '👫' },
  { value: '선생님지도필요', label: '선생님 지도가 필요해요', emoji: '👩‍🏫' },
]

export default function PersonalitySelector({
  gender,
  personality,
  learningStyle,
  onGenderChange,
  onPersonalityToggle,
  onLearningStyleChange,
  onNext,
}: PersonalitySelectorProps) {
  const isMaxPersonality = personality.length >= 2

  return (
    <div className="px-4 pt-2">
      <h2 className="text-lg font-bold text-gray-900">
        아이에 대해 알려주세요
      </h2>
      <p className="mt-1 text-sm text-gray-500">
        더 정확한 추천을 위해 아이의 성향을 선택해주세요
      </p>

      {/* 성별 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">성별</p>
        <div className="grid grid-cols-2 gap-2">
          {GENDERS.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => onGenderChange(item.value)}
              className={`flex items-center justify-center gap-2 rounded-xl border-2 px-4 py-3 text-sm font-medium transition-colors ${
                gender === item.value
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

      {/* 성격 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">
          성격 (최대 2개)
        </p>
        <div className="grid grid-cols-2 gap-2">
          {PERSONALITIES.map((item) => {
            const isSelected = personality.includes(item.value)
            const isDisabled = isMaxPersonality && !isSelected

            return (
              <button
                key={item.value}
                type="button"
                disabled={isDisabled}
                onClick={() => onPersonalityToggle(item.value)}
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

      {/* 학습 스타일 */}
      <div className="mt-6">
        <p className="mb-2 text-sm font-semibold text-gray-600">학습 스타일</p>
        <div className="flex flex-col gap-2">
          {LEARNING_STYLES.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => onLearningStyleChange(item.value)}
              className={`flex items-center gap-3 rounded-xl border-2 px-4 py-3.5 text-left text-sm font-medium transition-colors ${
                learningStyle === item.value
                  ? 'border-blue-500 bg-blue-50 text-blue-700'
                  : 'border-gray-200 bg-white text-gray-700 active:border-blue-300 active:bg-blue-50'
              }`}
            >
              <span className="text-lg">{item.emoji}</span>
              {item.label}
            </button>
          ))}
        </div>
      </div>

      <button
        type="button"
        onClick={onNext}
        className="mt-8 w-full rounded-xl bg-blue-500 py-3.5 text-base font-semibold text-white disabled:bg-gray-200 disabled:text-gray-400"
      >
        다음
      </button>
    </div>
  )
}
