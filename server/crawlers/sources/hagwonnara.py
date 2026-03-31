"""
학원나라 웹 스크래핑 크롤러.

URL: https://www.hagwonnara.com
학원나라 사이트에서 학원 목록 정보를 수집한다.

NOTE: 이 스크래퍼는 best-effort 구현이다. 사이트 구조가 변경되면
      CSS 셀렉터 상수를 업데이트해야 한다.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup, Tag

from crawlers.schemas import CrawlStats, NormalizedAcademy

logger = logging.getLogger(__name__)

# ── Site Configuration ──────────────────────────────────────────────
BASE_URL = "https://www.hagwonnara.com"
SEARCH_URL = f"{BASE_URL}/hakwon/list"
ROBOTS_URL = f"{BASE_URL}/robots.txt"

# CSS 셀렉터 상수 (사이트 구조 변경 시 여기만 수정)
SELECTORS = {
    "list_container": ".academy-list, .hakwon-list, .search-result-list",
    "list_item": ".academy-item, .hakwon-item, .search-result-item",
    "name": ".academy-name, .hakwon-name, h3 a, .title a",
    "address": ".academy-address, .hakwon-address, .address",
    "phone": ".academy-phone, .hakwon-phone, .phone, .tel",
    "category": ".academy-category, .hakwon-category, .category, .subject",
    "cost": ".academy-cost, .hakwon-cost, .cost, .fee",
    "capacity": ".academy-capacity, .hakwon-capacity, .capacity",
    "detail_link": ".academy-name a, .hakwon-name a, h3 a, .title a",
    "pagination_next": ".pagination .next a, .paging .next a, a.next",
}

# 주요 검색 지역
DEFAULT_REGIONS = [
    "서울",
    "부산",
    "대구",
    "인천",
    "광주",
    "대전",
    "울산",
    "세종",
    "경기",
    "강원",
    "충북",
    "충남",
    "전북",
    "전남",
    "경북",
    "경남",
    "제주",
]

RATE_LIMIT_DELAY = 2.0  # 0.5 req/sec
MAX_PAGES_PER_REGION = 50


class HagwonnaraCrawler:
    """학원나라 웹 스크래핑 크롤러."""

    source_name = "hagwonnara"

    def __init__(self, regions: list[str] | None = None) -> None:
        self.regions = regions or DEFAULT_REGIONS
        self.stats = CrawlStats(source=self.source_name)
        self._robots_allowed: bool | None = None

    # ── public API ──────────────────────────────────────────────────
    async def crawl(self) -> list[NormalizedAcademy]:
        """모든 지역의 학원 목록을 스크래핑한다."""
        results: list[NormalizedAcademy] = []

        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (compatible; YukjeonBot/1.0; "
                    "+https://github.com/yukjeon)"
                ),
            },
        ) as client:
            # robots.txt 확인
            if not await self._check_robots(client):
                logger.warning("robots.txt에 의해 크롤링 차단됨 — 중단")
                return results

            for region in self.regions:
                region_results = await self._crawl_region(client, region)
                results.extend(region_results)

        logger.info(self.stats.summary())
        return results

    # ── robots.txt ──────────────────────────────────────────────────
    async def _check_robots(self, client: httpx.AsyncClient) -> bool:
        """robots.txt를 확인하여 크롤링 허용 여부를 반환한다."""
        if self._robots_allowed is not None:
            return self._robots_allowed

        try:
            resp = await client.get(ROBOTS_URL)
            if resp.status_code == 200:
                text = resp.text.lower()
                # 간단한 robots.txt 파싱: Disallow: / 확인
                for line in text.splitlines():
                    line = line.strip()
                    if line.startswith("user-agent:") and "*" in line:
                        # 다음 Disallow를 확인
                        continue
                    if line.startswith("disallow:"):
                        path = line.split(":", 1)[1].strip()
                        if path == "/" or path.startswith("/hakwon"):
                            logger.warning(
                                "robots.txt Disallow 감지: %s",
                                path,
                            )
                            self._robots_allowed = False
                            return False
            # robots.txt가 없거나 명시적 차단이 없으면 허용
            self._robots_allowed = True
            return True
        except httpx.RequestError:
            # 확인 불가 시 보수적으로 허용
            logger.warning("robots.txt 확인 실패 — 크롤링 계속 진행")
            self._robots_allowed = True
            return True

    # ── region crawl ────────────────────────────────────────────────
    async def _crawl_region(
        self,
        client: httpx.AsyncClient,
        region: str,
    ) -> list[NormalizedAcademy]:
        """한 지역의 학원 목록 페이지를 순회한다."""
        results: list[NormalizedAcademy] = []
        page = 1
        retry_429_count = 0
        max_429_retries = 3

        while page <= MAX_PAGES_PER_REGION:
            params: dict[str, Any] = {
                "region": region,
                "page": page,
            }
            try:
                resp = await client.get(SEARCH_URL, params=params)
                resp.raise_for_status()
                retry_429_count = 0  # reset on success
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if status == 429:
                    retry_429_count += 1
                    if retry_429_count > max_429_retries:
                        logger.error("429 최대 재시도 초과 — 건너뜀 (region=%s)", region)
                        self.stats.errors += 1
                        break
                    logger.warning("Rate limited — 10초 대기 후 재시도 (%d/%d)", retry_429_count, max_429_retries)
                    await asyncio.sleep(10)
                    continue
                if status >= 500:
                    logger.error("서버 오류 %s — 재시도 중단", status)
                    self.stats.errors += 1
                    break
                logger.error("HTTP %s for region %s — 건너뜀", status, region)
                self.stats.errors += 1
                break
            except httpx.RequestError as exc:
                logger.error("요청 오류 %s: %s", region, exc)
                self.stats.errors += 1
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            items = self._extract_items(soup)
            if not items:
                break

            for item in items:
                academy = self._parse_item(item)
                if academy:
                    results.append(academy)
                    self.stats.total_fetched += 1
                else:
                    self.stats.validation_failed += 1

            # 다음 페이지 존재 여부 확인
            if not self._has_next_page(soup):
                break

            page += 1
            await asyncio.sleep(RATE_LIMIT_DELAY)

        logger.info("[%s] %d건 수집", region, len(results))
        return results

    # ── HTML parsing ────────────────────────────────────────────────
    def _extract_items(self, soup: BeautifulSoup) -> list[Tag]:
        """페이지에서 학원 목록 아이템들을 추출한다."""
        items = soup.select(SELECTORS["list_item"])
        if not items:
            logger.debug("목록 아이템을 찾을 수 없음 — 셀렉터 확인 필요")
        return items

    def _has_next_page(self, soup: BeautifulSoup) -> bool:
        """다음 페이지 링크가 존재하는지 확인한다."""
        next_link = soup.select_one(SELECTORS["pagination_next"])
        return next_link is not None

    def _parse_item(self, item: Tag) -> NormalizedAcademy | None:
        """HTML 아이템을 NormalizedAcademy로 변환한다."""
        name = self._select_text(item, SELECTORS["name"])
        if not name:
            return None

        address = self._select_text(item, SELECTORS["address"])
        if not address:
            return None

        phone = self._select_text(item, SELECTORS["phone"])
        cost_info = self._select_text(item, SELECTORS["cost"])
        capacity = self._select_text(item, SELECTORS["capacity"])

        raw_categories: list[str] = []
        category_text = self._select_text(item, SELECTORS["category"])
        if category_text:
            raw_categories = [c.strip() for c in category_text.split(",") if c.strip()]

        # 상세 링크
        source_url: str | None = None
        link_el = item.select_one(SELECTORS["detail_link"])
        if link_el and link_el.get("href"):
            source_url = urljoin(BASE_URL, str(link_el["href"]))

        # raw_data for source_hash computation
        raw_data: dict = {
            "name": name,
            "address": address,
            "phone": phone,
            "cost_info": cost_info,
            "capacity": capacity,
            "categories": raw_categories,
            "source_url": source_url,
        }

        return NormalizedAcademy(
            name=name,
            address=address,
            phone=phone or None,
            cost_info=cost_info or None,
            capacity=capacity or None,
            raw_categories=raw_categories,
            source_url=source_url,
            raw_data=raw_data,
        )

    @staticmethod
    def _select_text(parent: Tag, selector: str) -> str | None:
        """CSS 셀렉터로 요소를 찾아 텍스트를 반환한다."""
        el = parent.select_one(selector)
        if el:
            text = el.get_text(strip=True)
            return text if text else None
        return None
