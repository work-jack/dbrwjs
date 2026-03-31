"""
Category mapper.

Maps raw category strings from crawled data to standardized
category slugs using keyword matching.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

# Keyword dictionary: slug -> list of Korean keywords
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "math": ["수학", "주산", "연산", "수리", "사고력수학"],
    "english": ["영어", "english", "영어회화", "원어민", "스피킹"],
    "korean": ["국어", "논술", "독서", "글쓰기", "한국어"],
    "art": ["미술", "그림", "드로잉", "회화", "디자인", "공예", "서예"],
    "music": ["음악", "피아노", "바이올린", "첼로", "기타", "드럼", "플루트", "성악"],
    "physical": ["체육", "태권도", "수영", "축구", "농구", "발레", "댄스", "합기도", "유도", "검도"],
    "coding": ["코딩", "프로그래밍", "로봇", "로보틱스", "컴퓨터"],
    "science": ["과학", "실험", "물리", "화학", "생물"],
    "language_dev": ["언어치료", "언어발달", "사회성"],
    "arts_sports": ["예체능", "종합예술"],
    "development_center": ["발달센터", "발달지원", "발달교육", "치료센터"],
    "play_class": ["놀이교실", "놀이학교", "놀이수업", "놀이치료"],
    "sensory": ["감각통합", "감각발달", "감각치료", "감통"],
    "infant_physical": ["영유아체육", "유아체육", "영아체육", "베이비체육", "키즈체육"],
}

# Build reverse index for faster lookups: keyword -> slug
_KEYWORD_TO_SLUG: dict[str, str] = {}
for _slug, _keywords in CATEGORY_KEYWORDS.items():
    for _kw in _keywords:
        _KEYWORD_TO_SLUG[_kw] = _slug


def map_categories(raw_categories: list[str]) -> list[str]:
    """
    Map raw category strings to standardized slugs.

    Uses substring containment matching: if any keyword is found as a
    substring within a raw category string, the corresponding slug is added.

    Args:
        raw_categories: List of raw category strings from a data source.

    Returns:
        Deduplicated list of category slugs. Defaults to ["etc"] if no match.

    Examples:
        >>> map_categories(["수학학원", "영어학원"])
        ['math', 'english']
        >>> map_categories(["태권도 도장"])
        ['physical']
        >>> map_categories(["알 수 없는 카테고리"])
        ['etc']
    """
    if not raw_categories:
        return ["etc"]

    matched_slugs: set[str] = set()

    for raw_cat in raw_categories:
        raw_lower = raw_cat.lower().strip()
        if not raw_lower:
            continue

        for keyword, slug in _KEYWORD_TO_SLUG.items():
            if keyword.lower() in raw_lower:
                matched_slugs.add(slug)

    if not matched_slugs:
        return ["etc"]

    return sorted(matched_slugs)
