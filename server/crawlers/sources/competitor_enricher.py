"""
경쟁 플랫폼 데이터 보강 크롤러.

기존 DB의 학원을 경쟁 사이트에서 검색하여 추가 정보를 수집한다.
- 런즈 (learns.academy): 운영시간, 체험수업
- 파인듀 (findewmap.com): 셔틀, 체험수업

공개 검색 기능만 사용하며, 일반 사용자가 검색하는 것과 동일하다.
"""

from __future__ import annotations

import asyncio
import logging
import re
from dataclasses import dataclass, field

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

DELAY = 3.0  # seconds between requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


@dataclass
class EnrichmentResult:
    """경쟁 사이트에서 수집한 보강 데이터."""

    operating_hours: str | None = None
    has_trial_class: bool | None = None
    has_shuttle: bool | None = None

    @property
    def has_data(self) -> bool:
        return (
            self.operating_hours is not None
            or self.has_trial_class is not None
            or self.has_shuttle is not None
        )


@dataclass
class EnrichStats:
    """보강 작업 통계."""

    total: int = 0
    searched: int = 0
    enriched: int = 0
    updated_hours: int = 0
    updated_trial: int = 0
    updated_shuttle: int = 0
    errors: int = 0
    skipped_blocked: int = 0

    def summary(self) -> str:
        return (
            f"total={self.total} searched={self.searched} "
            f"enriched={self.enriched} "
            f"hours={self.updated_hours} trial={self.updated_trial} "
            f"shuttle={self.updated_shuttle} "
            f"errors={self.errors} blocked={self.skipped_blocked}"
        )


@dataclass
class SiteStatus:
    """각 사이트의 접근 가능 여부 추적."""

    learns_available: bool = True
    findew_available: bool = True
    learns_fail_count: int = 0
    findew_fail_count: int = 0
    max_consecutive_fails: int = 5

    def mark_learns_fail(self) -> None:
        self.learns_fail_count += 1
        if self.learns_fail_count >= self.max_consecutive_fails:
            self.learns_available = False
            logger.warning("런즈 접근 차단 감지 -- 비활성화")

    def mark_learns_ok(self) -> None:
        self.learns_fail_count = 0

    def mark_findew_fail(self) -> None:
        self.findew_fail_count += 1
        if self.findew_fail_count >= self.max_consecutive_fails:
            self.findew_available = False
            logger.warning("파인듀 접근 차단 감지 -- 비활성화")

    def mark_findew_ok(self) -> None:
        self.findew_fail_count = 0


class CompetitorEnricher:
    """경쟁 사이트에서 학원 정보를 검색하여 데이터를 보강한다."""

    def __init__(self) -> None:
        self.site_status = SiteStatus()

    async def check_robots_txt(self, client: httpx.AsyncClient) -> None:
        """robots.txt를 확인하여 크롤링 허용 여부를 판단한다."""
        for domain, attr in [
            ("https://learns.academy", "learns_available"),
            ("https://findewmap.com", "findew_available"),
        ]:
            try:
                r = await client.get(
                    f"{domain}/robots.txt",
                    headers={"User-Agent": USER_AGENT},
                    timeout=10,
                )
                if r.status_code == 200:
                    text = r.text.lower()
                    # 간단한 검사: Disallow: / 면 전체 차단
                    if "disallow: /" in text and "disallow: /\n" not in text:
                        # Disallow: /something 은 허용, Disallow: / 만 차단
                        pass
                    if "user-agent: *" in text:
                        lines = text.split("\n")
                        in_wildcard = False
                        for line in lines:
                            line = line.strip()
                            if line.startswith("user-agent: *"):
                                in_wildcard = True
                            elif line.startswith("user-agent:"):
                                in_wildcard = False
                            elif in_wildcard and line == "disallow: /":
                                logger.warning(
                                    "%s robots.txt가 전체 차단 -- 건너뜀", domain
                                )
                                setattr(self.site_status, attr, False)
                                break
                    logger.info("%s robots.txt 확인 완료", domain)
            except Exception as e:
                logger.debug("%s robots.txt 확인 실패 (무시): %s", domain, e)

    async def enrich_academy(
        self,
        client: httpx.AsyncClient,
        name: str,
        address: str,
    ) -> EnrichmentResult:
        """경쟁 사이트에서 학원을 검색하고 추가 정보를 추출한다."""
        result = EnrichmentResult()

        # 런즈 검색
        if self.site_status.learns_available:
            try:
                learns_result = await self._search_learns(client, name)
                if learns_result:
                    if learns_result.operating_hours:
                        result.operating_hours = learns_result.operating_hours
                    if learns_result.has_trial_class is not None:
                        result.has_trial_class = learns_result.has_trial_class
                    if learns_result.has_shuttle is not None:
                        result.has_shuttle = learns_result.has_shuttle
                    self.site_status.mark_learns_ok()
                else:
                    self.site_status.mark_learns_fail()
            except Exception as e:
                logger.debug("런즈 검색 실패 (%s): %s", name, e)
                self.site_status.mark_learns_fail()

            await asyncio.sleep(DELAY)

        # 파인듀 검색
        if self.site_status.findew_available:
            try:
                findew_result = await self._search_findew(client, name)
                if findew_result:
                    if findew_result.has_shuttle is not None and result.has_shuttle is None:
                        result.has_shuttle = findew_result.has_shuttle
                    if (
                        result.has_trial_class is None
                        and findew_result.has_trial_class is not None
                    ):
                        result.has_trial_class = findew_result.has_trial_class
                    self.site_status.mark_findew_ok()
                else:
                    self.site_status.mark_findew_fail()
            except Exception as e:
                logger.debug("파인듀 검색 실패 (%s): %s", name, e)
                self.site_status.mark_findew_fail()

            await asyncio.sleep(DELAY)

        return result

    async def _search_learns(
        self,
        client: httpx.AsyncClient,
        name: str,
    ) -> EnrichmentResult | None:
        """learns.academy에서 학원을 검색한다."""
        url = "https://learns.academy/search"
        try:
            r = await client.get(
                url,
                params={"q": name},
                headers={"User-Agent": USER_AGENT},
                timeout=10,
                follow_redirects=True,
            )
            if r.status_code in (403, 429):
                logger.warning("런즈 차단 (HTTP %d)", r.status_code)
                return None
            if r.status_code != 200:
                return None

            soup = BeautifulSoup(r.text, "html.parser")
            result = EnrichmentResult()
            text = soup.get_text()

            # 운영시간 패턴: "평일 09:00~18:00", "월~금 14:00-22:00", "운영시간 ..."
            hours_patterns = [
                re.compile(
                    r"(?:평일|월[~\-]금|운영시간|영업시간)[:\s]*([\d]{1,2}:\d{2}\s*[~\-]\s*[\d]{1,2}:\d{2})"
                ),
                re.compile(
                    r"(?:토요일|토)[:\s]*([\d]{1,2}:\d{2}\s*[~\-]\s*[\d]{1,2}:\d{2})"
                ),
            ]
            for pattern in hours_patterns:
                match = pattern.search(text)
                if match:
                    result.operating_hours = match.group(0).strip()
                    break

            # 체험수업/레벨테스트
            trial_keywords = ["체험수업", "무료체험", "레벨테스트", "체험 수업"]
            if any(kw in text for kw in trial_keywords):
                result.has_trial_class = True

            # 셔틀
            shuttle_keywords = ["셔틀", "통학차량", "차량운행", "픽업"]
            if any(kw in text for kw in shuttle_keywords):
                result.has_shuttle = True

            return result
        except httpx.TimeoutException:
            logger.debug("런즈 타임아웃 (%s)", name)
            return None
        except Exception:
            return None

    async def _search_findew(
        self,
        client: httpx.AsyncClient,
        name: str,
    ) -> EnrichmentResult | None:
        """findewmap.com에서 학원을 검색한다."""
        url = "https://findewmap.com/search"
        try:
            r = await client.get(
                url,
                params={"keyword": name},
                headers={"User-Agent": USER_AGENT},
                timeout=10,
                follow_redirects=True,
            )
            if r.status_code in (403, 429):
                logger.warning("파인듀 차단 (HTTP %d)", r.status_code)
                return None
            if r.status_code != 200:
                return None

            soup = BeautifulSoup(r.text, "html.parser")
            result = EnrichmentResult()
            text = soup.get_text()

            # 셔틀/차량
            shuttle_keywords = ["셔틀", "차량운행", "통학차량", "픽업서비스"]
            if any(kw in text for kw in shuttle_keywords):
                result.has_shuttle = True

            # 체험수업
            trial_keywords = ["청강", "체험수업", "무료체험", "체험 수업"]
            if any(kw in text for kw in trial_keywords):
                result.has_trial_class = True

            return result
        except httpx.TimeoutException:
            logger.debug("파인듀 타임아웃 (%s)", name)
            return None
        except Exception:
            return None
