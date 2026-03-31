"""
카카오맵 로컬 검색 API 크롤러.

API: https://dapi.kakao.com/v2/local/search/keyword.json
검색 키워드별 학원/교습소 정보를 수집한다.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from crawlers.schemas import CrawlStats, NormalizedAcademy

logger = logging.getLogger(__name__)

# ── API Configuration ───────────────────────────────────────────────
API_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"

SEARCH_KEYWORDS = [
    "학원",
    "교습소",
    "과외",
    "스터디",
    # 카테고리별 세분화 키워드
    "미술학원",
    "태권도",
    "피아노학원",
    "코딩학원",
    "수학학원",
    "영어학원",
    "체육관",
    "댄스학원",
    "발레학원",
    "수영장",
    "음악학원",
    # 스포츠/체육 확장
    "키즈스포츠",
    "스포츠센터",
    "주니어스포츠",
    "축구교실",
    "체조교실",
    "유아체육",
    "키즈체육",
    # 영유아/발달 확장
    "발달센터",
    "놀이교실",
    "언어치료",
    "감각통합",
    "언어발달",
    "놀이치료",
    "발달치료",
    "심리상담",
    "아동상담",
    # 입시/보습 확장
    "보습학원",
    "입시학원",
    "논술학원",
    "독서실",
]

# 주요 지역 키워드 (검색어 조합에 사용)
DEFAULT_REGIONS = [
    "서울특별시",
    "부산광역시",
    "대구광역시",
    "인천광역시",
    "광주광역시",
    "대전광역시",
    "울산광역시",
    "세종특별자치시",
    "경기도",
    "강원특별자치도",
    "충청북도",
    "충청남도",
    "전북특별자치도",
    "전라남도",
    "경상북도",
    "경상남도",
    "제주특별자치도",
]

MAX_PAGE = 45
PAGE_SIZE = 15
RATE_LIMIT_DELAY = 0.1  # 10 req/sec


class KakaoCrawler:
    """카카오맵 로컬 검색 크롤러."""

    source_name = "kakao"

    def __init__(self, api_key: str, regions: list[str] | None = None) -> None:
        self.api_key = api_key
        self.regions = regions or DEFAULT_REGIONS
        self.stats = CrawlStats(source=self.source_name)
        self._seen_ids: set[str] = set()  # place id 기반 중복 제거

    # ── public API ──────────────────────────────────────────────────
    async def crawl(self) -> list[NormalizedAcademy]:
        """모든 지역 + 키워드 조합으로 검색 결과를 수집한다."""
        results: list[NormalizedAcademy] = []
        headers = {"Authorization": f"KakaoAK {self.api_key}"}

        async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
            for region in self.regions:
                for keyword in SEARCH_KEYWORDS:
                    query = f"{region} {keyword}"
                    hits = await self._search_all_pages(client, query)
                    results.extend(hits)

        logger.info(self.stats.summary())
        return results

    # ── internal ────────────────────────────────────────────────────
    async def _search_all_pages(
        self,
        client: httpx.AsyncClient,
        query: str,
    ) -> list[NormalizedAcademy]:
        """한 검색어에 대해 전체 페이지를 순회한다 (최대 45페이지)."""
        results: list[NormalizedAcademy] = []
        retry_429_count = 0
        max_429_retries = 3

        for page in range(1, MAX_PAGE + 1):
            params: dict[str, Any] = {
                "query": query,
                "page": page,
                "size": PAGE_SIZE,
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
                        logger.error("429 최대 재시도 초과 — 건너뜀 (query=%s)", query)
                        self.stats.errors += 1
                        break
                    logger.warning("Rate limited — 5초 대기 후 재시도 (%d/%d)", retry_429_count, max_429_retries)
                    await asyncio.sleep(5)
                    continue
                if status >= 500:
                    logger.error("서버 오류 %s — 건너뜀", status)
                    self.stats.errors += 1
                    break
                # 4xx (401/403 등) → 건너뜀
                logger.error("HTTP %s for query '%s' — 건너뜀", status, query)
                self.stats.errors += 1
                break
            except httpx.RequestError as exc:
                logger.error("요청 오류: %s", exc)
                self.stats.errors += 1
                break

            data = resp.json()
            documents = data.get("documents", [])
            if not documents:
                break

            for doc in documents:
                academy = self._parse_document(doc)
                if academy is None:
                    self.stats.validation_failed += 1
                    continue
                # place id 기반 중복 제거
                place_id = doc.get("id", "")
                if place_id in self._seen_ids:
                    self.stats.skipped += 1
                    continue
                self._seen_ids.add(place_id)
                results.append(academy)
                self.stats.total_fetched += 1

            meta = data.get("meta", {})
            if meta.get("is_end", True):
                break

            await asyncio.sleep(RATE_LIMIT_DELAY)

        return results

    @staticmethod
    def _parse_document(doc: dict[str, Any]) -> NormalizedAcademy | None:
        """카카오 검색 결과 문서를 NormalizedAcademy로 변환한다."""
        name = (doc.get("place_name") or "").strip()
        if not name:
            return None

        address = (doc.get("road_address_name") or "").strip()
        if not address:
            address = (doc.get("address_name") or "").strip()
        if not address:
            return None

        # 카카오맵은 WGS84 좌표 제공 (x=longitude, y=latitude)
        latitude: float | None = None
        longitude: float | None = None
        try:
            y = doc.get("y")
            x = doc.get("x")
            if y and x:
                latitude = float(y)
                longitude = float(x)
        except (ValueError, TypeError):
            pass

        phone = (doc.get("phone") or "").strip() or None
        source_url = (doc.get("place_url") or "").strip() or None

        # 카테고리: "교육 > 학원 > 수학학원" → ["교육", "학원", "수학학원"]
        raw_categories: list[str] = []
        category_str = (doc.get("category_name") or "").strip()
        if category_str:
            raw_categories = [c.strip() for c in category_str.split(">") if c.strip()]

        return NormalizedAcademy(
            name=name,
            address=address,
            latitude=latitude,
            longitude=longitude,
            phone=phone,
            source_url=source_url,
            raw_categories=raw_categories,
            source_identifier=doc.get("id"),
            raw_data=doc,
        )
