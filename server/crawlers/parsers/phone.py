"""
Korean phone number normalizer.

Normalizes phone numbers to standard Korean format (e.g., "02-555-1234")
and validates against known area code and mobile prefixes.
"""

from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)

# Valid Korean area codes (landline)
_AREA_CODES_2 = {"02"}  # Seoul
_AREA_CODES_3 = {
    "031", "032", "033",  # Gyeonggi, Incheon, Gangwon
    "041", "042", "043", "044",  # Chungcheong, Daejeon, Sejong
    "051", "052", "053", "054", "055",  # Gyeongsang, Busan, Ulsan, Daegu
    "061", "062", "063", "064",  # Jeolla, Gwangju, Jeju
}

# Valid mobile prefixes
_MOBILE_PREFIXES = {"010", "011", "016", "017", "018", "019"}

# Special service numbers
_SPECIAL_PREFIXES = {"070", "080", "1588", "1577", "1544", "1566", "1600", "1644", "1661", "1899"}

# Strip everything except digits
_RE_DIGITS = re.compile(r"\d+")


def normalize_phone(raw: str | None) -> str | None:
    """
    Normalize a Korean phone number to standard hyphenated format.

    Args:
        raw: Raw phone string (may contain spaces, dots, parentheses, etc.).

    Returns:
        Normalized phone string like "02-555-1234", "010-1234-5678",
        or None if the input is invalid.

    Examples:
        >>> normalize_phone("02)555-1234")
        '02-555-1234'
        >>> normalize_phone("010.1234.5678")
        '010-1234-5678'
        >>> normalize_phone("invalid")
        None
    """
    if not raw:
        return None

    # Extract all digits
    digits = "".join(_RE_DIGITS.findall(raw))

    if not digits:
        return None

    # Try Seoul (02) - 2-digit area code
    if digits.startswith("02"):
        rest = digits[2:]
        if len(rest) == 7:
            return f"02-{rest[:3]}-{rest[3:]}"
        if len(rest) == 8:
            return f"02-{rest[:4]}-{rest[4:]}"
        return None

    # Try 3-digit area codes (landline)
    prefix3 = digits[:3]
    if prefix3 in _AREA_CODES_3:
        rest = digits[3:]
        if len(rest) == 7:
            return f"{prefix3}-{rest[:3]}-{rest[3:]}"
        if len(rest) == 8:
            return f"{prefix3}-{rest[:4]}-{rest[4:]}"
        return None

    # Try mobile prefixes
    if prefix3 in _MOBILE_PREFIXES:
        rest = digits[3:]
        if len(rest) == 7:
            return f"{prefix3}-{rest[:3]}-{rest[3:]}"
        if len(rest) == 8:
            return f"{prefix3}-{rest[:4]}-{rest[4:]}"
        return None

    # Try 070 (internet phone)
    if digits.startswith("070"):
        rest = digits[3:]
        if len(rest) == 7:
            return f"070-{rest[:3]}-{rest[3:]}"
        if len(rest) == 8:
            return f"070-{rest[:4]}-{rest[4:]}"
        return None

    # Try special service numbers (1588-xxxx, etc.)
    for sp in _SPECIAL_PREFIXES:
        if digits.startswith(sp) and len(sp) == 4:
            rest = digits[4:]
            if len(rest) == 4:
                return f"{sp}-{rest}"
            return None

    logger.debug("Could not normalize phone number: %s (digits: %s)", raw, digits)
    return None
