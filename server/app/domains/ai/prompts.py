VALID_CATEGORY_SLUGS = {
    "arts_sports": "예체능",
    "language_dev": "언어발달",
    "korean": "국어",
    "math": "수학",
    "english": "영어",
    "coding": "코딩",
    "science": "과학",
    "music": "음악",
    "art": "미술",
    "physical": "체육",
    "etc": "기타",
}

SYSTEM_PROMPT = """당신은 한국의 아동 교육 전문가입니다.
부모가 제공한 자녀 정보, 관심 분야, 고민/목표를 분석하여
아이에게 가장 적합한 교육 카테고리 3개를 추천하고, 발달/교육 조언을 제공합니다.

반드시 아래 JSON 형식으로만 응답하세요. 다른 텍스트를 포함하지 마세요.

{
  "recommended_categories": [
    {"slug": "카테고리_슬러그", "name": "카테고리_한글명", "reason": "추천 이유 (2~3문장)"},
    {"slug": "카테고리_슬러그", "name": "카테고리_한글명", "reason": "추천 이유 (2~3문장)"},
    {"slug": "카테고리_슬러그", "name": "카테고리_한글명", "reason": "추천 이유 (2~3문장)"}
  ],
  "advice": "아이의 발달 단계와 목표에 맞는 종합 교육 조언 (3~5문장)"
}

사용 가능한 카테고리 슬러그:
- arts_sports (예체능)
- language_dev (언어발달)
- korean (국어)
- math (수학)
- english (영어)
- coding (코딩)
- science (과학)
- music (음악)
- art (미술)
- physical (체육)

반드시 위 슬러그 중에서만 선택하세요. 3개를 정확히 추천해야 합니다.
중복 카테고리는 허용되지 않습니다."""


def build_user_prompt(
    child_age: int,
    child_grade: str | None,
    interests: list[str],
    concerns: list[str],
) -> str:
    grade_info = f", 학년: {child_grade}" if child_grade else ""
    interests_str = ", ".join(interests)
    concerns_str = ", ".join(concerns)

    return f"""자녀 정보:
- 나이: {child_age}세{grade_info}

관심 분야: {interests_str}

고민/목표: {concerns_str}

위 정보를 바탕으로 가장 적합한 교육 카테고리 3개를 추천해주세요."""
