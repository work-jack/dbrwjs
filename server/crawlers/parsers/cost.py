"""
Korean cost text extractor.

Extracts min/max monthly cost values from free-form Korean cost
description text commonly found in academy listings.
"""

from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)

# Pattern: "만원" or "만" (10,000 KRW units)
# Examples: "25만원", "25만", "40만원"
_RE_MAN_WON = re.compile(r"(\d+(?:\.\d+)?)\s*만\s*(?:원)?")

# Pattern: plain digits with optional commas, followed by "원"
# Examples: "150,000원", "250000원"
_RE_PLAIN_WON = re.compile(r"([\d,]+)\s*원")

# Pattern: range with "~" or "~" (tilde)
# Examples: "25만~40만", "25만원~40만원", "150,000원~250,000원"
_RE_RANGE_TILDE = re.compile(r"[~\~]")

# Pattern: "무료" (free)
_RE_FREE = re.compile(r"무료")


def extract_cost(text: str | None) -> tuple[int | None, int | None]:
    """
    Extract min/max monthly cost from Korean cost description text.

    Args:
        text: Free-form cost description string.

    Returns:
        Tuple of (min_won, max_won) in KRW. Either or both may be None
        if extraction fails. Returns (0, 0) for "무료" (free).

    Examples:
        >>> extract_cost("월 25만원~40만원")
        (250000, 400000)
        >>> extract_cost("150,000원")
        (150000, 150000)
        >>> extract_cost("20만~35만")
        (200000, 350000)
        >>> extract_cost("무료")
        (0, 0)
        >>> extract_cost(None)
        (None, None)
    """
    if not text:
        return None, None

    text = text.strip()
    if not text:
        return None, None

    # Check for free
    if _RE_FREE.search(text):
        return 0, 0

    # Split by tilde to handle ranges
    parts = _RE_RANGE_TILDE.split(text)

    if len(parts) >= 2:
        # Range: extract from each part
        min_val = _extract_single_value(parts[0])
        max_val = _extract_single_value(parts[1])
        return min_val, max_val

    # Single value
    val = _extract_single_value(text)
    if val is not None:
        return val, val

    return None, None


def _extract_single_value(text: str) -> int | None:
    """
    Extract a single cost value from text.

    Tries "만원"/"만" pattern first, then plain "원" pattern.

    Args:
        text: Text fragment potentially containing a cost value.

    Returns:
        Cost value in KRW (won), or None if not found.
    """
    text = text.strip()

    # Try "만원" / "만" pattern (units of 10,000)
    m = _RE_MAN_WON.search(text)
    if m:
        try:
            value = float(m.group(1))
            return int(value * 10_000)
        except ValueError:
            pass

    # Try plain "원" pattern with commas
    m = _RE_PLAIN_WON.search(text)
    if m:
        try:
            digits = m.group(1).replace(",", "")
            return int(digits)
        except ValueError:
            pass

    # Try bare number (digits only, at least 4 digits to avoid false positives)
    bare = re.search(r"([\d,]{4,})", text)
    if bare:
        try:
            digits = bare.group(1).replace(",", "")
            return int(digits)
        except ValueError:
            pass

    return None
