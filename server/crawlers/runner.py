"""
크롤링 파이프라인 CLI 실행기.

Usage:
    cd server && uv run python -m crawlers.runner --source kakao --region 서울특별시
    cd server && uv run python -m crawlers.runner --source public_api
    cd server && uv run python -m crawlers.runner --source all
    cd server && uv run python -m crawlers.runner --mode verify_status
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from typing import Any

from crawlers.pipeline import run_pipeline
from crawlers.schemas import CrawlStats

logger = logging.getLogger("crawlers")

VALID_SOURCES = ("public_api", "kakao", "naver", "hagwonnara", "all")
VALID_MODES = ("crawl", "verify_status")


def _get_settings() -> Any:
    """앱 설정을 로드한다."""
    from app.config import settings

    return settings


def _build_crawlers(
    source: str,
    regions: list[str] | None,
) -> list[Any]:
    """지정된 소스에 맞는 크롤러 인스턴스들을 생성한다."""
    settings = _get_settings()
    crawlers: list[Any] = []

    if source in ("public_api", "all"):
        from crawlers.sources.public_data import PublicDataCrawler

        api_key = settings.NEIS_API_KEY or settings.DATA_GO_KR_API_KEY
        if not api_key:
            logger.error("NEIS_API_KEY 또는 DATA_GO_KR_API_KEY가 설정되지 않음 — public_api 건너뜀")
        else:
            crawlers.append(PublicDataCrawler(api_key=api_key, regions=regions))

    if source in ("kakao", "all"):
        from crawlers.sources.kakao import KakaoCrawler

        api_key = settings.KAKAO_REST_API_KEY or settings.KAKAO_CLIENT_SECRET
        if not api_key:
            logger.error(
                "KAKAO_REST_API_KEY 또는 KAKAO_CLIENT_SECRET가 설정되지 않음"
                " — kakao 건너뜀"
            )
        else:
            crawlers.append(KakaoCrawler(api_key=api_key, regions=regions))

    if source in ("naver", "all"):
        from crawlers.sources.naver import NaverCrawler

        client_id = settings.NAVER_CLIENT_ID
        client_secret = settings.NAVER_CLIENT_SECRET
        if not client_id or not client_secret:
            logger.error(
                "NAVER_CLIENT_ID/NAVER_CLIENT_SECRET가 설정되지 않음"
                " — naver 건너뜀"
            )
        else:
            crawlers.append(
                NaverCrawler(
                    client_id=client_id,
                    client_secret=client_secret,
                    regions=regions,
                )
            )

    if source in ("hagwonnara", "all"):
        from crawlers.sources.hagwonnara import HagwonnaraCrawler

        region_short = None
        if regions:
            # 긴 지역명에서 짧은 이름 추출 (e.g., "서울특별시" → "서울")
            region_short = [r.replace("특별시", "").replace("광역시", "")[:2] for r in regions]
        crawlers.append(HagwonnaraCrawler(regions=region_short))

    return crawlers


async def _run_crawl(source: str, regions: list[str] | None) -> None:
    """크롤링을 실행한다. 각 크롤러를 pipeline을 통해 실행한다."""
    crawlers = _build_crawlers(source, regions)
    if not crawlers:
        logger.error("실행할 크롤러가 없습니다.")
        return

    all_stats: list[CrawlStats] = []

    for crawler in crawlers:
        logger.info("=== %s 크롤러 시작 ===", crawler.source_name)
        try:
            stats = await run_pipeline(crawler)
            all_stats.append(stats)
            logger.info(
                "=== %s 크롤러 완료: %s ===",
                crawler.source_name,
                stats.summary(),
            )
        except Exception:
            logger.exception("%s 크롤러 실행 중 오류 발생", crawler.source_name)

    # 전체 요약 출력
    _print_summary(all_stats)


async def _run_verify_status() -> None:
    """영업 상태 검증을 실행한다."""
    # TODO: 공공데이터 폐업 여부 확인, 국세청 사업자등록번호 API 연동
    logger.info("영업 상태 검증 모드 — 아직 구현되지 않았습니다.")
    logger.info("향후 구현 예정:")
    logger.info("  1. 공공데이터 폐업일 확인 → status='deleted'")
    logger.info("  2. 국세청 사업자등록번호 API → 영업중/휴업/폐업")
    logger.info("  3. 지도 API 재검색 미검색 → status='hidden'")


def _print_summary(stats: list[CrawlStats]) -> None:
    """크롤링 결과 요약을 출력한다."""
    print("\n" + "=" * 60)
    print(" 크롤링 결과 요약")
    print("=" * 60)
    total_fetched = 0
    total_inserted = 0
    total_updated = 0
    total_merged = 0
    total_errors = 0
    for s in stats:
        print(f"  {s.summary()}")
        total_fetched += s.total_fetched
        total_inserted += s.inserted
        total_updated += s.updated
        total_merged += s.merged
        total_errors += s.errors
    print(f"\n  총 수집: {total_fetched}건")
    print(f"  신규: {total_inserted}건 | 갱신: {total_updated}건 | 병합: {total_merged}건 | 오류: {total_errors}건")
    print("=" * 60 + "\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(
        description="육전 크롤링 파이프라인 실행기",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  uv run python -m crawlers.runner --source kakao --region 서울특별시\n"
            "  uv run python -m crawlers.runner --source public_api\n"
            "  uv run python -m crawlers.runner --source all\n"
            "  uv run python -m crawlers.runner --mode verify_status\n"
        ),
    )
    parser.add_argument(
        "--source",
        choices=VALID_SOURCES,
        default="all",
        help="크롤링 소스 (default: all)",
    )
    parser.add_argument(
        "--region",
        type=str,
        nargs="*",
        help="크롤링 대상 지역 (e.g., 서울특별시 경기도)",
    )
    parser.add_argument(
        "--mode",
        choices=VALID_MODES,
        default="crawl",
        help="실행 모드 (default: crawl)",
    )
    parser.add_argument(
        "--log-level",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        default="INFO",
        help="로그 레벨 (default: INFO)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """CLI 진입점."""
    args = parse_args(argv)

    # 로깅 설정
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger.info("크롤링 파이프라인 시작 (mode=%s, source=%s)", args.mode, args.source)

    try:
        if args.mode == "verify_status":
            asyncio.run(_run_verify_status())
        else:
            asyncio.run(_run_crawl(args.source, args.region))
    except KeyboardInterrupt:
        print("\n중단됨 (KeyboardInterrupt)")
        sys.exit(130)
    except Exception:
        logger.exception("크롤링 파이프라인 실행 중 오류 발생")
        sys.exit(1)

    logger.info("크롤링 파이프라인 완료")


if __name__ == "__main__":
    main()
