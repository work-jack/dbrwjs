"""
네이버 검색 API 크롤러.

API: https://openapi.naver.com/v1/search/local.json
네이버 지역 검색으로 학원 정보를 수집한다.

NOTE: 네이버 좌표는 KATECH(TM128) 좌표계를 사용한다.
      정확한 WGS84 변환 대신, 좌표 필드는 비워두고
      카카오 지오코딩으로 주소 기반 좌표를 취득하는 방식을 권장한다.
"""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any

import httpx

from crawlers.schemas import CrawlStats, NormalizedAcademy

logger = logging.getLogger(__name__)

# ── API Configuration ───────────────────────────────────────────────
API_URL = "https://openapi.naver.com/v1/search/local.json"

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

DEFAULT_REGIONS = [
    "서울 강남구",
    "서울 서초구",
    "서울 송파구",
    "서울 마포구",
    "서울 강서구",
    "서울 노원구",
    "서울 중구",
    "부산 해운대구",
    "부산 남구",
    "대구 수성구",
    "인천 남동구",
    "광주 북구",
    "대전 유성구",
    "경기 성남시",
    "경기 수원시",
    "경기 용인시",
    "경기 고양시",
]

MAX_START = 1000
PAGE_SIZE = 100  # display: 최대 100
RATE_LIMIT_DELAY = 0.1  # 10 req/sec

# HTML 태그 제거용 정규식
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    """HTML 태그를 제거한다."""
    return _HTML_TAG_RE.sub("", text).strip()


class NaverCrawler:
    """네이버 지역 검색 크롤러."""

    source_name = "naver"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        regions: list[str] | None = None,
    ) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.regions = regions or DEFAULT_REGIONS
        self.stats = CrawlStats(source=self.source_name)
        self._seen_keys: set[str] = set()  # (name+address) 기반 중복 제거

    # ── public API ──────────────────────────────────────────────────
    async def crawl(self) -> list[NormalizedAcademy]:
        """모든 지역 + 키워드 조합으로 검색 결과를 수집한다."""
        results: list[NormalizedAcademy] = []
        headers = {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret,
        }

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
        """한 검색어에 대해 전체 페이지를 순회한다."""
        results: list[NormalizedAcademy] = []
        start = 1
        retry_429_count = 0
        max_429_retries = 3

        while start <= MAX_START:
            params: dict[str, Any] = {
                "query": query,
                "display": PAGE_SIZE,
                "start": start,
                "sort": "comment",  # 리뷰 많은 순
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
                logger.error("HTTP %s for query '%s' — 건너뜀", status, query)
                self.stats.errors += 1
                break
            except httpx.RequestError as exc:
                logger.error("요청 오류: %s", exc)
                self.stats.errors += 1
                break

            data = resp.json()
            items = data.get("items", [])
            if not items:
                break

            for item in items:
                academy = self._parse_item(item)
                if academy is None:
                    self.stats.validation_failed += 1
                    continue
                # 이름+주소 기반 중복 제거
                dedup_key = f"{academy.name}|{academy.address}"
                if dedup_key in self._seen_keys:
                    self.stats.skipped += 1
                    continue
                self._seen_keys.add(dedup_key)
                results.append(academy)
                self.stats.total_fetched += 1

            total = data.get("total", 0)
            if start + PAGE_SIZE > min(total, MAX_START):
                break

            start += PAGE_SIZE
            await asyncio.sleep(RATE_LIMIT_DELAY)

        return results

    @staticmethod
    def _parse_item(item: dict[str, Any]) -> NormalizedAcademy | None:
        """네이버 검색 결과 아이템을 NormalizedAcademy로 변환한다."""
        raw_title = item.get("title", "")
        name = strip_html(raw_title)
        if not name:
            return None

        address = (item.get("roadAddress") or item.get("address") or "").strip()
        if not address:
            return None

        phone = (item.get("telephone") or "").strip() or None
        website = (item.get("link") or "").strip() or None

        # 카테고리
        raw_categories: list[str] = []
        category = (item.get("category") or "").strip()
        if category:
            raw_categories = [c.strip() for c in category.split(">") if c.strip()]

        # NOTE: 네이버 좌표 (mapx, mapy)는 KATECH 좌표계이므로 WGS84 변환이 필요하다.
        # TODO: 정확한 좌표 변환 구현 또는 카카오 지오코딩 fallback 사용
        # 현재는 좌표를 생략하고, 파이프라인의 지오코딩 단계에서 주소 기반으로 보정한다.

        return NormalizedAcademy(
            name=name,
            address=address,
            phone=phone,
            website=website,
            raw_categories=raw_categories,
            raw_data=item,
        )
