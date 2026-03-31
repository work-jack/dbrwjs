"""
Category mapper.

Maps raw category strings from crawled data to standardized
category slugs using keyword matching.
Also extracts categories from academy names as fallback.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

# Keyword dictionary: slug -> list of Korean keywords
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "math": ["수학", "주산", "연산", "수리", "사고력수학", "수학과", "매쓰"],
    "english": ["영어", "english", "영어회화", "원어민", "스피킹", "토익", "토플", "영어학원", "잉글리쉬"],
    "korean": [
        "국어", "논술", "독서", "글쓰기", "한국어", "독해", "작문",
        "보습", "종합학원", "입시", "내신", "재수", "편입",
    ],
    "art": ["미술", "그림", "드로잉", "회화", "디자인", "공예", "서예", "웹툰", "만화", "조형"],
    "music": [
        "음악", "피아노", "바이올린", "첼로", "기타", "드럼", "플루트", "성악",
        "악기", "우쿨렐레", "작곡", "음악학원", "뮤직",
    ],
    "physical": [
        "체육", "태권도", "수영", "축구", "농구", "발레", "댄스", "합기도", "유도", "검도",
        "스포츠", "체조", "무용", "탁구", "배드민턴", "야구", "테니스", "골프",
        "킥복싱", "복싱", "주짓수", "크로스핏", "헬스", "필라테스",
        "클라이밍", "인라인", "스케이트", "스키",
    ],
    "coding": ["코딩", "프로그래밍", "로봇", "로보틱스", "컴퓨터", "AI", "소프트웨어", "앱개발"],
    "science": ["과학", "실험", "물리", "화학", "생물", "지구과학", "탐구"],
    "language_dev": ["언어치료", "언어발달", "사회성", "언어교실", "말더듬", "조음"],
    "arts_sports": ["예체능", "종합예술"],
    "development_center": [
        "발달센터", "발달지원", "발달교육", "치료센터",
        "발달치료", "심리상담", "아동상담", "심리치료", "행동치료", "ABA",
    ],
    "play_class": ["놀이교실", "놀이학교", "놀이수업", "놀이치료", "키즈카페학원"],
    "sensory": ["감각통합", "감각발달", "감각치료", "감통"],
    "infant_physical": [
        "영유아체육", "유아체육", "영아체육", "베이비체육", "키즈체육",
        "키즈스포츠", "주니어스포츠", "어린이체육", "유아스포츠",
        "키즈짐", "키즈풋살", "키즈축구", "유아축구", "어린이축구",
        "키즈발레", "유아발레", "키즈수영", "유아수영",
    ],
}

# Build reverse index for faster lookups: keyword -> slug
_KEYWORD_TO_SLUG: dict[str, str] = {}
for _slug, _keywords in CATEGORY_KEYWORDS.items():
    for _kw in _keywords:
        _KEYWORD_TO_SLUG[_kw.lower()] = _slug


def map_categories(raw_categories: list[str], academy_name: str = "") -> list[str]:
    """
    Map raw category strings to standardized slugs.

    Uses substring containment matching. Also checks academy_name
    as fallback when raw_categories don't produce a match.

    Args:
        raw_categories: List of raw category strings from a data source.
        academy_name: Academy name for additional keyword extraction.

    Returns:
        Deduplicated list of category slugs. Defaults to ["etc"] if no match.
    """
    matched_slugs: set[str] = set()

    # 1. raw_categories에서 매칭
    for raw_cat in (raw_categories or []):
        raw_lower = raw_cat.lower().strip()
        if not raw_lower:
            continue
        for keyword, slug in _KEYWORD_TO_SLUG.items():
            if keyword in raw_lower:
                matched_slugs.add(slug)

    # 2. 매칭 안 되면 학원 이름에서 추출 시도
    if not matched_slugs and academy_name:
        name_lower = academy_name.lower()
        for keyword, slug in _KEYWORD_TO_SLUG.items():
            if keyword in name_lower:
                matched_slugs.add(slug)

    if not matched_slugs:
        return ["etc"]

    return sorted(matched_slugs)
