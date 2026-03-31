"""
Trust score calculator for crawled academy records.

Assigns a 0-100 score based on verification signals to determine
whether a crawled academy is real and should be shown to users.

Score thresholds:
    >= 60  -> 'active'   (auto-publish)
    >= 20  -> 'pending'  (admin review needed)
    <  20  -> 'hidden'   (low confidence)
"""

from __future__ import annotations

import logging
import math
import re

from crawlers.schemas import NormalizedAcademy

logger = logging.getLogger(__name__)

# Korean area codes mapped to region_depth1 values
_AREA_CODE_TO_REGION: dict[str, list[str]] = {
    "02": ["서울", "서울특별시"],
    "031": ["경기", "경기도"],
    "032": ["인천", "인천광역시"],
    "033": ["강원", "강원도", "강원특별자치도"],
    "041": ["충남", "충청남도"],
    "042": ["대전", "대전광역시"],
    "043": ["충북", "충청북도"],
    "044": ["세종", "세종특별자치시"],
    "051": ["부산", "부산광역시"],
    "052": ["울산", "울산광역시"],
    "053": ["대구", "대구광역시"],
    "054": ["경북", "경상북도"],
    "055": ["경남", "경상남도"],
    "061": ["전남", "전라남도"],
    "062": ["광주", "광주광역시"],
    "063": ["전북", "전라북도", "전북특별자치도"],
    "064": ["제주", "제주특별자치도"],
}

# Build reverse mapping: region keyword -> set of area codes
_REGION_TO_AREA_CODES: dict[str, set[str]] = {}
for _code, _regions in _AREA_CODE_TO_REGION.items():
    for _r in _regions:
        _REGION_TO_AREA_CODES.setdefault(_r, set()).add(_code)

_RE_DIGITS = re.compile(r"\d+")


def haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate the great-circle distance between two points in meters.

    Uses the Haversine formula with Earth radius = 6,371,000 m.

    Args:
        lat1, lng1: First point (latitude, longitude in degrees).
        lat2, lng2: Second point (latitude, longitude in degrees).

    Returns:
        Distance in meters.
    """
    R = 6_371_000  # Earth radius in meters

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def phone_area_matches_region(phone: str, region: str | None) -> bool:
    """
    Check if a phone number's area code matches the given region.

    Args:
        phone: Normalized phone string (e.g. "02-555-1234").
        region: Region depth1 string (e.g. "서울특별시").

    Returns:
        True if the area code matches the region, or if validation
        is not possible (mobile numbers, no region provided).
    """
    if not phone or not region:
        return False

    digits = "".join(_RE_DIGITS.findall(phone))
    if not digits:
        return False

    # Mobile numbers (010, 011, etc.) are valid anywhere
    mobile_prefixes = {"010", "011", "016", "017", "018", "019"}
    if digits[:3] in mobile_prefixes:
        return True

    # Special numbers (070, 1588, etc.) are valid anywhere
    if digits.startswith("070") or digits[:4].startswith("15") or digits[:4].startswith("16"):
        return True

    # Extract area code
    area_code: str | None = None
    if digits.startswith("02"):
        area_code = "02"
    elif len(digits) >= 3:
        area_code = digits[:3]

    if area_code is None:
        return False

    # Check if area code is valid for this region
    for region_key, codes in _REGION_TO_AREA_CODES.items():
        if region_key in region and area_code in codes:
            return True

    return False


class TrustScorer:
    """
    Calculates trust scores for crawled academy records.

    Each verification signal contributes points toward a 0-100 score.
    """

    async def calculate(
        self,
        academy: NormalizedAcademy,
        source_name: str,
        existing_sources: list[str],
        geocode_result: tuple[float, float] | None,
        business_status: str | None,
    ) -> int:
        """
        Calculate trust score based on verification signals.

        Args:
            academy: The normalized academy record.
            source_name: Current crawling source name.
            existing_sources: Sources where this academy was already found.
            geocode_result: Geocoded (lat, lng) or None if geocoding failed.
            business_status: One of 'active', 'closed', 'suspended', 'unknown', or None.

        Returns:
            Trust score between 0 and 100.
        """
        score = 0

        # +35: Public data registration (교육청/공공데이터)
        public_sources = {"public_api", "gg_academy", "gg_martial", "gg_tutoring", "data_go_kr"}
        all_sources_set = set(existing_sources + [source_name])
        if all_sources_set & public_sources:
            score += 35

        # +20: Found in multiple sources
        if len(all_sources_set) >= 2:
            score += 20

        # +20: Business registration active (국세청)
        if business_status == "active":
            score += 20

        # +10: Geocoding success (address is real)
        if geocode_result is not None:
            score += 10

        # +10: Coordinates match geocoded address (within 500m)
        if geocode_result and academy.latitude and academy.longitude:
            distance = haversine(
                academy.latitude,
                academy.longitude,
                geocode_result[0],
                geocode_result[1],
            )
            if distance <= 500:
                score += 10

        # +5: Phone number valid format + area code matches region
        if academy.phone and phone_area_matches_region(academy.phone, academy.region_depth1):
            score += 5

        # +5: Category mapping success (education-related)
        if academy.category_slugs and any(s != "etc" for s in academy.category_slugs):
            score += 5

        logger.debug(
            "Trust score for '%s': %d (source=%s, sources=%s)",
            academy.name,
            score,
            source_name,
            all_sources_set,
        )

        return min(score, 100)

    def determine_status(self, score: int) -> str:
        """
        Determine academy status based on trust score.

        Args:
            score: Trust score (0-100).

        Returns:
            'active', 'pending', or 'hidden'.
        """
        if score >= 60:
            return "active"
        elif score >= 20:
            return "pending"
        else:
            return "hidden"
