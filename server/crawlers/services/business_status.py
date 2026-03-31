"""
Business status checker (placeholder).

Will integrate with the National Tax Service (국세청) business
registration API for verifying academy operating status.
Actual API integration will be added later.
"""

from __future__ import annotations

import logging
from typing import Literal

logger = logging.getLogger(__name__)

BusinessStatus = Literal["active", "closed", "suspended", "unknown"]


async def check_status(business_number: str | None) -> BusinessStatus:
    """
    Check the operating status of a business by registration number.

    This is a placeholder implementation. The actual integration with
    the National Tax Service API will be added in a future iteration.

    Args:
        business_number: Korean business registration number
            (e.g., "123-45-67890").

    Returns:
        One of 'active', 'closed', 'suspended', or 'unknown'.
    """
    if not business_number:
        logger.debug("No business number provided, returning 'unknown'")
        return "unknown"

    # TODO: Integrate with 국세청 사업자등록상태 조회 API
    # https://www.data.go.kr/data/15081808/openapi.do
    logger.info(
        "Business status check for %s: returning 'unknown' (placeholder)",
        business_number,
    )
    return "unknown"
