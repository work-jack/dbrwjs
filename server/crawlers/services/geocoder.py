"""
Kakao geocoding service.

Uses the Kakao REST API to convert Korean addresses to
WGS84 (latitude, longitude) coordinates.
"""

from __future__ import annotations

import asyncio
import logging
import time

import httpx

from crawlers.config import get_kakao_rest_api_key

logger = logging.getLogger(__name__)

_KAKAO_GEOCODE_URL = "https://dapi.kakao.com/v2/local/search/address.json"


class KakaoGeocoder:
    """
    Geocoding service using the Kakao REST API.

    Features:
    - In-session address cache to avoid redundant API calls.
    - Rate limiting (default 10 requests/second).
    """

    def __init__(
        self,
        *,
        requests_per_second: float = 10.0,
        api_key: str | None = None,
    ) -> None:
        self._api_key = api_key or get_kakao_rest_api_key()
        self._cache: dict[str, tuple[float, float] | None] = {}
        self._min_interval = 1.0 / requests_per_second
        self._last_request_time: float = 0.0
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(10.0),
                headers={"Authorization": f"KakaoAK {self._api_key}"},
            )
        return self._client

    async def _rate_limit(self) -> None:
        """Enforce rate limiting between requests."""
        now = time.monotonic()
        elapsed = now - self._last_request_time
        if elapsed < self._min_interval:
            await asyncio.sleep(self._min_interval - elapsed)
        self._last_request_time = time.monotonic()

    async def geocode(self, address: str) -> tuple[float, float] | None:
        """
        Geocode a Korean address to (latitude, longitude).

        Args:
            address: Korean address string.

        Returns:
            Tuple of (latitude, longitude) or None if geocoding fails.
        """
        if not address or not address.strip():
            return None

        address = address.strip()

        # Check cache
        if address in self._cache:
            logger.debug("Geocode cache hit: %s", address)
            return self._cache[address]

        try:
            await self._rate_limit()

            client = await self._get_client()
            response = await client.get(
                _KAKAO_GEOCODE_URL,
                params={"query": address},
            )
            response.raise_for_status()

            data = response.json()
            documents = data.get("documents", [])

            if not documents:
                logger.debug("No geocode results for: %s", address)
                self._cache[address] = None
                return None

            doc = documents[0]
            lat = float(doc["y"])
            lng = float(doc["x"])
            result = (lat, lng)

            self._cache[address] = result
            logger.debug("Geocoded %s -> (%f, %f)", address, lat, lng)
            return result

        except httpx.HTTPStatusError as e:
            logger.warning("Kakao geocode HTTP error for '%s': %s", address, e)
            return None
        except (httpx.RequestError, KeyError, ValueError) as e:
            logger.warning("Kakao geocode error for '%s': %s", address, e)
            return None

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None
