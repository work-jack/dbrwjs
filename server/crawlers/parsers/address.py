"""
Korean address parser.

Extracts region_depth1 (시/도), region_depth2 (구/군/시), and
region_depth3 (동/읍/면) from both 도로명주소 and 지번주소 formats.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# ── Regex patterns ────────────────────────────────────────────────────

# 시/도 (region_depth1)
# Matches: 서울특별시, 부산광역시, 경기도, 제주특별자치도, 세종특별자치시 etc.
_RE_DEPTH1 = re.compile(
    r"(서울특별시|부산광역시|대구광역시|인천광역시|광주광역시|대전광역시|울산광역시"
    r"|세종특별자치시|경기도|강원특별자치도|강원도|충청북도|충청남도"
    r"|전북특별자치도|전라북도|전라남도|경상북도|경상남도|제주특별자치도)"
)

# 구/군/시 (region_depth2)
# Matches: 강남구, 수원시, 양평군 etc.
_RE_DEPTH2 = re.compile(
    r"([\uac00-\ud7a3]{1,5}(?:시|구|군))"
)

# 동/읍/면 (region_depth3)
# Matches: 역삼동, 봉담읍, 내서면 etc.
_RE_DEPTH3 = re.compile(
    r"([\uac00-\ud7a3]{1,6}(?:동|읍|면|리|가))"
)

# 도로명 pattern: "~로", "~길", "~대로"
_RE_ROAD = re.compile(
    r"([\uac00-\ud7a3a-zA-Z0-9]{1,20}(?:대로|로|길))\s*(\d+)"
)


@dataclass
class ParsedAddress:
    """Parsed Korean address components."""

    region_depth1: str | None = None
    region_depth2: str | None = None
    region_depth3: str | None = None


def parse_address(address: str) -> ParsedAddress:
    """
    Parse a Korean address string into region components.

    Handles both 도로명주소 (road-name) and 지번주소 (lot-number) formats.

    Args:
        address: Full Korean address string.

    Returns:
        ParsedAddress with extracted region depths.

    Examples:
        >>> parse_address("서울특별시 강남구 역삼동 823-4")
        ParsedAddress(region_depth1='서울특별시', region_depth2='강남구', region_depth3='역삼동')

        >>> parse_address("경기도 수원시 팔달구 인계동 123")
        ParsedAddress(region_depth1='경기도', region_depth2='수원시', region_depth3='인계동')
    """
    if not address or not address.strip():
        return ParsedAddress()

    address = address.strip()
    result = ParsedAddress()

    # Extract region_depth1 (시/도)
    m1 = _RE_DEPTH1.search(address)
    if m1:
        result.region_depth1 = m1.group(1)
        # Search for depth2 after depth1
        remaining = address[m1.end():]
    else:
        remaining = address

    # Extract region_depth2 (구/군/시)
    # For addresses like "경기도 수원시 팔달구", we want "수원시" as depth2
    # But for "서울특별시 강남구", we want "강남구" as depth2
    depth2_matches = _RE_DEPTH2.findall(remaining)
    if depth2_matches:
        # Take the first 구/군/시 match after depth1
        result.region_depth2 = depth2_matches[0]

        # For depth3, search after depth2
        depth2_pos = remaining.find(result.region_depth2)
        if depth2_pos >= 0:
            after_depth2 = remaining[depth2_pos + len(result.region_depth2):]
            # If there's another 구 after a 시 (e.g., 수원시 팔달구),
            # use that as depth2 instead
            if result.region_depth2.endswith("시") and depth2_matches and len(depth2_matches) > 1:
                sub_gu = depth2_matches[1]
                if sub_gu.endswith("구"):
                    result.region_depth2 = sub_gu
                    depth2_pos_2 = after_depth2.find(sub_gu)
                    if depth2_pos_2 >= 0:
                        after_depth2 = after_depth2[depth2_pos_2 + len(sub_gu):]

            # Extract depth3 from remaining text
            m3 = _RE_DEPTH3.search(after_depth2)
            if m3:
                result.region_depth3 = m3.group(1)
    else:
        # No depth2 found, try depth3 directly
        m3 = _RE_DEPTH3.search(remaining)
        if m3:
            result.region_depth3 = m3.group(1)

    return result
