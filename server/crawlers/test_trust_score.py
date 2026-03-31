"""
Trust score calculation test script.

Usage:
    cd server && uv run python -m crawlers.test_trust_score
"""

from __future__ import annotations

import asyncio

from crawlers.schemas import NormalizedAcademy
from crawlers.services.trust_scorer import TrustScorer, haversine, phone_area_matches_region


def _header(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


async def main() -> None:
    scorer = TrustScorer()

    # ── Test 1: High-trust academy (public_api + geocoded + phone + category) ──
    _header("Test 1: High-trust academy")
    academy1 = NormalizedAcademy(
        name="강남엘리트수학학원",
        address="서울특별시 강남구 역삼동 123-45",
        region_depth1="서울특별시",
        region_depth2="강남구",
        region_depth3="역삼동",
        latitude=37.4979,
        longitude=127.0276,
        phone="02-555-1234",
        category_slugs=["math", "academic"],
    )
    score1 = await scorer.calculate(
        academy=academy1,
        source_name="public_api",
        existing_sources=["kakao"],
        geocode_result=(37.4980, 127.0275),  # very close
        business_status="active",
    )
    status1 = scorer.determine_status(score1)
    print(f"  Score: {score1} -> Status: {status1}")
    print(f"  Expected: 100 -> active (30+20+20+10+10+5+5)")
    assert score1 == 100, f"Expected 100, got {score1}"
    assert status1 == "active"

    # ── Test 2: Medium-trust academy (single source, geocoded, phone) ──
    _header("Test 2: Medium-trust academy (single source)")
    academy2 = NormalizedAcademy(
        name="동작피아노교습소",
        address="서울특별시 동작구 상도동 55",
        region_depth1="서울특별시",
        region_depth2="동작구",
        latitude=37.4969,
        longitude=126.9536,
        phone="02-823-4567",
        category_slugs=["music"],
    )
    score2 = await scorer.calculate(
        academy=academy2,
        source_name="kakao",
        existing_sources=[],
        geocode_result=(37.4970, 126.9535),
        business_status="unknown",
    )
    status2 = scorer.determine_status(score2)
    print(f"  Score: {score2} -> Status: {status2}")
    print(f"  Expected: 30 -> hidden (0+0+0+10+10+5+5)")
    assert score2 == 30, f"Expected 30, got {score2}"
    assert status2 == "hidden"

    # ── Test 3: Low-trust academy (minimal data) ──
    _header("Test 3: Low-trust academy (minimal data)")
    academy3 = NormalizedAcademy(
        name="무명학원",
        address="경기도 어딘가",
        category_slugs=["etc"],
    )
    score3 = await scorer.calculate(
        academy=academy3,
        source_name="hagwonnara",
        existing_sources=[],
        geocode_result=None,
        business_status=None,
    )
    status3 = scorer.determine_status(score3)
    print(f"  Score: {score3} -> Status: {status3}")
    print(f"  Expected: 0 -> hidden")
    assert score3 == 0, f"Expected 0, got {score3}"
    assert status3 == "hidden"

    # ── Test 4: Pending academy (public_api only, no geocode) ──
    _header("Test 4: Pending-range academy")
    academy4 = NormalizedAcademy(
        name="서초영어학원",
        address="서울특별시 서초구 반포동 10",
        region_depth1="서울특별시",
        phone="02-533-9999",
        category_slugs=["english"],
    )
    score4 = await scorer.calculate(
        academy=academy4,
        source_name="public_api",
        existing_sources=[],
        geocode_result=None,
        business_status="unknown",
    )
    status4 = scorer.determine_status(score4)
    print(f"  Score: {score4} -> Status: {status4}")
    print(f"  Expected: 40 -> pending (30+0+0+0+0+5+5)")
    assert score4 == 40, f"Expected 40, got {score4}"
    assert status4 == "pending"

    # ── Test 5: Haversine helper ──
    _header("Test 5: Haversine distance")
    d = haversine(37.4979, 127.0276, 37.4980, 127.0275)
    print(f"  Distance: {d:.1f}m (should be ~14m)")
    assert d < 50, f"Expected < 50m, got {d}"

    d_far = haversine(37.4979, 127.0276, 37.5100, 127.0500)
    print(f"  Far distance: {d_far:.0f}m (should be > 2000m)")
    assert d_far > 2000, f"Expected > 2000m, got {d_far}"

    # ── Test 6: Phone area code matching ──
    _header("Test 6: Phone area code matching")
    assert phone_area_matches_region("02-555-1234", "서울특별시") is True
    print("  02-555-1234 + 서울특별시 -> True")
    assert phone_area_matches_region("031-555-1234", "경기도") is True
    print("  031-555-1234 + 경기도 -> True")
    assert phone_area_matches_region("02-555-1234", "부산광역시") is False
    print("  02-555-1234 + 부산광역시 -> False")
    assert phone_area_matches_region("010-1234-5678", "부산광역시") is True
    print("  010-1234-5678 + 부산광역시 -> True (mobile)")

    # ── Test 7: Coordinates far apart -> no coordinate match bonus ──
    _header("Test 7: Coordinates far from geocoded result")
    academy7 = NormalizedAcademy(
        name="부산테스트학원",
        address="부산광역시 해운대구 우동",
        region_depth1="부산광역시",
        latitude=35.1631,
        longitude=129.1636,
        phone="051-747-1234",
        category_slugs=["art"],
    )
    score7 = await scorer.calculate(
        academy=academy7,
        source_name="public_api",
        existing_sources=["naver"],
        geocode_result=(37.5665, 126.9780),  # Seoul coordinates (very far)
        business_status="unknown",
    )
    status7 = scorer.determine_status(score7)
    print(f"  Score: {score7} -> Status: {status7}")
    print(f"  Expected: 70 -> active (30+20+0+10+0+5+5)")
    assert score7 == 70, f"Expected 70, got {score7}"
    assert status7 == "active"

    _header("All tests passed")


if __name__ == "__main__":
    asyncio.run(main())
