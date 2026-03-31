import json
import logging
import time
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.config import settings
from app.domains.ai.models import AiRecommendation
from app.domains.ai.prompts import (
    SYSTEM_PROMPT, VALID_CATEGORY_SLUGS, ALLOWED_INTERESTS, ALLOWED_CONCERNS,
    build_user_prompt,
)
from app.domains.ai.schemas import (
    CategoryRecommendation,
    RecommendationResponse,
    SurveyRequest,
)
from app.domains.user.models import Child

logger = logging.getLogger(__name__)

RECOMMENDATION_COOLDOWN_DAYS = 30


def _current_year() -> int:
    return datetime.now(timezone.utc).year


def _retry_info(rec: AiRecommendation) -> tuple[bool, str | None]:
    """Calculate retry availability based on 30-day cooldown."""
    now = datetime.now(timezone.utc)
    created = rec.created_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    elapsed = now - created
    if elapsed >= timedelta(days=RECOMMENDATION_COOLDOWN_DAYS):
        return True, None
    retry_at = created + timedelta(days=RECOMMENDATION_COOLDOWN_DAYS)
    return False, retry_at.isoformat()


def _to_response(rec: AiRecommendation) -> RecommendationResponse:
    categories = rec.recommended_categories or []
    can_retry, retry_available_at = _retry_info(rec)
    return RecommendationResponse(
        id=rec.id,
        child_id=rec.child_id,
        child_age=rec.child_age,
        child_grade=rec.child_grade,
        interests=list(rec.interests),
        concerns=list(rec.concerns),
        recommended_categories=[CategoryRecommendation(**c) for c in categories],
        advice=rec.advice or "",
        created_at=rec.created_at,
        can_retry=can_retry,
        retry_available_at=retry_available_at,
    )


async def get_recommendation(
    db: AsyncSession, user_id: UUID, child_id: UUID
) -> RecommendationResponse:
    """Get the latest recommendation for a child."""
    # Verify child belongs to user
    child = await db.get(Child, child_id)
    if child is None:
        raise NotFoundException("자녀를 찾을 수 없습니다.")
    if child.user_id != user_id:
        raise ForbiddenException("접근 권한이 없습니다.")

    stmt = (
        select(AiRecommendation)
        .where(AiRecommendation.child_id == child_id)
        .order_by(AiRecommendation.created_at.desc())
        .limit(1)
    )
    result = await db.execute(stmt)
    rec = result.scalar_one_or_none()

    if rec is None:
        raise NotFoundException("추천 결과가 없습니다.")

    return _to_response(rec)


async def submit_survey(
    db: AsyncSession, user_id: UUID, request: SurveyRequest
) -> RecommendationResponse:
    """Submit survey and get AI recommendation."""
    # Verify child belongs to user
    child = await db.get(Child, request.child_id)
    if child is None:
        raise NotFoundException("자녀를 찾을 수 없습니다.")
    if child.user_id != user_id:
        raise ForbiddenException("접근 권한이 없습니다.")

    # Check if latest recommendation is within 30-day cooldown
    stmt = (
        select(AiRecommendation)
        .where(AiRecommendation.child_id == request.child_id)
        .order_by(AiRecommendation.created_at.desc())
        .limit(1)
    )
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing is not None:
        can_retry, retry_available_at = _retry_info(existing)
        if not can_retry:
            now = datetime.now(timezone.utc)
            created = existing.created_at
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            days_remaining = RECOMMENDATION_COOLDOWN_DAYS - (now - created).days
            raise ConflictException(
                f"{days_remaining}일 후에 다시 추천받을 수 있습니다."
            )

    # 입력값 검증 — 허용된 값만 통과 (prompt injection 방지)
    valid_interests = [i for i in request.interests if i in ALLOWED_INTERESTS]
    valid_concerns = [c for c in request.concerns if c in ALLOWED_CONCERNS]
    if not valid_interests:
        raise BadRequestException("유효한 관심 분야를 1개 이상 선택해주세요.")

    child_age = _current_year() - child.birth_year

    # Call OpenAI API or mock
    start_time = time.time()
    ai_result = await _call_openai_api(child_age, child.grade, valid_interests, valid_concerns)
    elapsed_ms = int((time.time() - start_time) * 1000)

    # Save to DB (keep history, don't delete old ones)
    rec = AiRecommendation(
        user_id=user_id,
        child_id=request.child_id,
        child_age=child_age,
        child_grade=child.grade,
        interests=request.interests,
        concerns=request.concerns,
        recommended_categories=ai_result["recommended_categories"],
        advice=ai_result["advice"],
        response_time_ms=elapsed_ms,
    )
    db.add(rec)
    await db.flush()
    await db.refresh(rec)

    return _to_response(rec)


async def _call_openai_api(
    child_age: int,
    child_grade: str | None,
    interests: list[str],
    concerns: list[str],
) -> dict:
    """Call OpenAI API or return mock if no API key."""
    if not settings.OPENAI_API_KEY:
        return _mock_response(interests)

    try:
        from openai import AsyncOpenAI

        # 싱글톤 클라이언트
        if not hasattr(_call_openai_api, "_client"):
            _call_openai_api._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        client = _call_openai_api._client
        user_prompt = build_user_prompt(child_age, child_grade, interests, concerns)

        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
        )

        content = response.choices[0].message.content
        if content is None:
            raise BadRequestException("AI 응답이 비어있습니다.")

        parsed = json.loads(content)

        # Validate response structure
        categories = parsed.get("recommended_categories", [])
        if not isinstance(categories, list) or len(categories) != 3:
            raise BadRequestException("AI 응답 형식이 올바르지 않습니다.")

        for cat in categories:
            if cat.get("slug") not in VALID_CATEGORY_SLUGS:
                raise BadRequestException("AI 응답에 유효하지 않은 카테고리가 포함되어 있습니다.")

        return {
            "recommended_categories": categories,
            "advice": parsed.get("advice", ""),
        }
    except json.JSONDecodeError:
        logger.exception("Failed to parse OpenAI API response")
        return _mock_response(interests)
    except Exception:
        logger.exception("OpenAI API call failed")
        return _mock_response(interests)


def _mock_response(interests: list[str]) -> dict:
    """Return mock response for testing when API key is not set."""
    # Map interests to category slugs
    interest_to_slug = {
        "수학": ("math", "수학"),
        "영어": ("english", "영어"),
        "국어": ("korean", "국어"),
        "과학": ("science", "과학"),
        "미술": ("art", "미술"),
        "음악": ("music", "음악"),
        "체육": ("physical", "체육"),
        "댄스": ("arts_sports", "예체능"),
        "언어발달": ("language_dev", "언어발달"),
        "감각통합": ("arts_sports", "예체능"),
        "사회성": ("language_dev", "언어발달"),
        "코딩": ("coding", "코딩"),
        "로봇": ("coding", "코딩"),
    }

    selected: list[dict[str, str]] = []
    used_slugs: set[str] = set()

    for interest in interests:
        if interest in interest_to_slug and interest_to_slug[interest][0] not in used_slugs:
            slug, name = interest_to_slug[interest]
            selected.append({
                "slug": slug,
                "name": name,
                "reason": f"아이의 {interest} 분야 관심도를 고려하여 추천합니다. 체계적인 학습을 통해 실력을 키울 수 있습니다.",
            })
            used_slugs.add(slug)

    # Fill remaining slots with defaults
    defaults = [
        ("arts_sports", "예체능", "다양한 예체능 활동을 통해 아이의 창의성과 신체 발달을 도울 수 있습니다."),
        ("math", "수학", "논리적 사고력을 기르는 데 도움이 됩니다. 기초부터 탄탄히 쌓아가면 좋습니다."),
        ("english", "영어", "글로벌 시대에 필수적인 영어 능력을 조기에 키워주는 것이 좋습니다."),
        ("korean", "국어", "모든 학습의 기초가 되는 국어 능력을 향상시킬 수 있습니다."),
        ("coding", "코딩", "디지털 시대에 맞는 논리적 사고력과 문제 해결 능력을 키울 수 있습니다."),
    ]

    for slug, name, reason in defaults:
        if len(selected) >= 3:
            break
        if slug not in used_slugs:
            selected.append({"slug": slug, "name": name, "reason": reason})
            used_slugs.add(slug)

    return {
        "recommended_categories": selected[:3],
        "advice": (
            "아이의 관심 분야와 발달 단계를 고려한 추천입니다. "
            "아이가 즐겁게 참여할 수 있는 환경을 만들어주세요. "
            "한 번에 너무 많은 활동보다는 2~3가지에 집중하는 것이 효과적입니다. "
            "아이의 반응을 관찰하면서 흥미를 보이는 분야를 깊이 있게 탐구할 수 있도록 지원해주세요."
        ),
    }
