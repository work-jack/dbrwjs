"""
공공데이터 API 크롤러 — 나이스(NEIS) 학원교습소 정보 API.

Source: https://open.neis.go.kr/hub/acaInsTiInfo
교육부에서 제공하는 학원 및 교습소 인허가 정보를 수집한다.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from crawlers.schemas import CrawlStats, NormalizedAcademy

logger = logging.getLogger(__name__)

# ── API Configuration ───────────────────────────────────────────────
API_URL = "https://open.neis.go.kr/hub/acaInsTiInfo"

# 시도교육청 코드 (ATPT_OFCDC_SC_CODE)
REGION_CODES: dict[str, str] = {
    "서울특별시": "B10",
    "부산광역시": "C10",
    "대구광역시": "D10",
    "인천광역시": "E10",
    "광주광역시": "F10",
    "대전광역시": "G10",
    "울산광역시": "H10",
    "세종특별자치시": "I10",
    "경기도": "J10",
    "강원특별자치도": "K10",
    "충청북도": "M10",
    "충청남도": "N10",
    "전북특별자치도": "P10",
    "전라남도": "Q10",
    "경상북도": "R10",
    "경상남도": "S10",
    "제주특별자치도": "T10",
}

PAGE_SIZE = 1000
RATE_LIMIT_DELAY = 0.2  # 5 req/sec


class PublicDataCrawler:
    """나이스 학원교습소 정보 API 크롤러."""

    source_name = "public_api"

    def __init__(self, api_key: str, regions: list[str] | None = None) -> None:
        self.api_key = api_key
        self.regions = regions or list(REGION_CODES.keys())
        self.stats = CrawlStats(source=self.source_name)

    # ── public API ──────────────────────────────────────────────────
    async def crawl(self) -> list[NormalizedAcademy]:
        """모든 지정 지역의 학원 정보를 수집한다."""
        results: list[NormalizedAcademy] = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for region in self.regions:
                code = REGION_CODES.get(region)
                if code is None:
                    logger.warning("알 수 없는 지역: %s — 건너뜀", region)
                    continue
                region_results = await self._crawl_region(client, code, region)
                results.extend(region_results)
        logger.info(self.stats.summary())
        return results

    # ── internal ────────────────────────────────────────────────────
    async def _crawl_region(
        self,
        client: httpx.AsyncClient,
        region_code: str,
        region_name: str,
    ) -> list[NormalizedAcademy]:
        """한 시도교육청 코드에 해당하는 전체 페이지를 순회한다."""
        results: list[NormalizedAcademy] = []
        page_index = 1
        retry_429_count = 0
        max_429_retries = 3

        while True:
            params: dict[str, Any] = {
                "KEY": self.api_key,
                "Type": "json",
                "pIndex": page_index,
                "pSize": PAGE_SIZE,
                "ATPT_OFCDC_SC_CODE": region_code,
            }
            try:
                resp = await client.get(API_URL, params=params)
                resp.raise_for_status()
                retry_429_count = 0  # reset on success
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if status == 429:
                    retry_429_count += 1
                    if retry_429_count > max_429_retries:
                        logger.error("429 최대 재시도 초과 — 건너뜀 (region=%s)", region_name)
                        self.stats.errors += 1
                        break
                    logger.warning("Rate limited — 10초 대기 후 재시도 (%d/%d)", retry_429_count, max_429_retries)
                    await asyncio.sleep(10)
                    continue
                if status >= 500:
                    logger.error("서버 오류 %s — 재시도", status)
                    self.stats.errors += 1
                    await asyncio.sleep(5)
                    continue
                logger.error("HTTP %s for region %s — 건너뜀", status, region_name)
                self.stats.errors += 1
                break
            except httpx.RequestError as exc:
                logger.error("요청 오류 %s: %s", region_name, exc)
                self.stats.errors += 1
                break

            data = resp.json()
            rows = self._extract_rows(data)
            if rows is None:
                # 더 이상 데이터 없음 또는 오류 응답
                break

            for row in rows:
                academy = self._parse_row(row, region_name)
                if academy:
                    results.append(academy)
                    self.stats.total_fetched += 1
                else:
                    self.stats.validation_failed += 1

            if len(rows) < PAGE_SIZE:
                break

            page_index += 1
            await asyncio.sleep(RATE_LIMIT_DELAY)

        logger.info("[%s] %d건 수집", region_name, len(results))
        return results

    @staticmethod
    def _extract_rows(data: dict[str, Any]) -> list[dict[str, Any]] | None:
        """JSON 응답에서 row 목록을 추출한다."""
        aca_info = data.get("acaInsTiInfo")
        if not aca_info or not isinstance(aca_info, list):
            return None
        # NEIS API 구조: [{ "head": [...] }, { "row": [...] }]
        for item in aca_info:
            if "row" in item:
                return item["row"]
        return None

    @staticmethod
    def _parse_row(
        row: dict[str, Any],
        region_name: str,
    ) -> NormalizedAcademy | None:
        """API 응답 row를 NormalizedAcademy로 변환한다."""
        name = (row.get("ACA_NM") or "").strip()
        if not name:
            return None

        road_addr = (row.get("FA_RDNMA") or "").strip()
        road_detail = (row.get("FA_RDNDA") or "").strip()
        address = f"{road_addr} {road_detail}".strip()
        if not address:
            address = (row.get("FA_RDNMA") or "").strip()

        phone_raw = (row.get("THCC_OTCM") or "").strip()
        phone = phone_raw if phone_raw and phone_raw != "." else None

        raw_categories: list[str] = []
        course = (row.get("LE_CRSE_NM") or "").strip()
        if course:
            raw_categories = [c.strip() for c in course.split(",") if c.strip()]

        cost_info = (row.get("PSNBY_THCC") or "").strip() or None
        capacity = (row.get("TOFOR_SMTOT") or "").strip() or None

        return NormalizedAcademy(
            name=name,
            address=address,
            region_depth1=region_name,
            phone=phone,
            raw_categories=raw_categories,
            cost_info=cost_info,
            capacity=capacity,
            source_identifier=row.get("ACA_ASNUM"),
            raw_data=row,
        )
