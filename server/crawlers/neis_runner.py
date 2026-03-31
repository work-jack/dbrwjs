"""
NEIS 데이터 보강 CLI 실행기.

기존 학원 데이터에 교습비/대상 연령 정보를 추가한다.

Usage:
    cd server && uv run python -m crawlers.neis_runner --region 서울
    cd server && uv run python -m crawlers.neis_runner --all
    cd server && uv run python -m crawlers.neis_runner --region 서울 --log-level DEBUG
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys

from crawlers.sources.neis_enricher import REGION_CODES, EnrichStats, NEISEnricher

logger = logging.getLogger("crawlers.neis_runner")


def _get_config() -> tuple[str, str]:
    """API 키와 DB URL을 가져온다."""
    from app.config import settings

    api_key = settings.NEIS_API_KEY
    if not api_key:
        raise EnvironmentError("NEIS_API_KEY가 설정되지 않았습니다.")
    db_url = settings.CRAWL_DATABASE_URL
    return api_key, db_url


def _print_summary(all_stats: list[EnrichStats]) -> None:
    """보강 결과 요약을 출력한다."""
    print("\n" + "=" * 60)
    print(" NEIS 데이터 보강 결과")
    print("=" * 60)
    total_fetched = 0
    total_matched = 0
    total_updated = 0
    total_errors = 0
    for s in all_stats:
        print(f"  {s.summary()}")
        total_fetched += s.total_fetched
        total_matched += s.matched
        total_updated += s.updated
        total_errors += s.errors
    print(f"\n  총 NEIS 레코드: {total_fetched}건")
    print(f"  매칭: {total_matched}건 | 업데이트: {total_updated}건 | 오류: {total_errors}건")
    if total_fetched > 0:
        print(f"  매칭률: {total_matched / total_fetched * 100:.1f}%")
    print("=" * 60 + "\n")


async def _run(regions: list[str] | None, run_all: bool) -> None:
    """보강 작업을 실행한다."""
    api_key, db_url = _get_config()
    enricher = NEISEnricher(api_key=api_key, db_url=db_url)

    if run_all:
        all_stats = await enricher.enrich_all()
    elif regions:
        all_stats = []
        for region in regions:
            if region not in REGION_CODES:
                logger.error(
                    "알 수 없는 지역: %s (가능한 지역: %s)",
                    region,
                    ", ".join(REGION_CODES.keys()),
                )
                continue
            stats = await enricher.enrich_region(region)
            all_stats.append(stats)
    else:
        logger.error("--region 또는 --all 옵션을 지정해주세요.")
        return

    _print_summary(all_stats)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(
        description="NEIS 데이터 기반 학원 정보 보강 (교습비, 대상 연령)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  uv run python -m crawlers.neis_runner --region 서울\n"
            "  uv run python -m crawlers.neis_runner --region 서울 부산\n"
            "  uv run python -m crawlers.neis_runner --all\n"
        ),
    )
    parser.add_argument(
        "--region",
        type=str,
        nargs="*",
        help=f"보강 대상 지역 ({', '.join(REGION_CODES.keys())})",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="전체 지역 보강",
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

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger.info("NEIS 데이터 보강 시작")

    try:
        asyncio.run(_run(args.region, args.all))
    except KeyboardInterrupt:
        print("\n중단됨 (KeyboardInterrupt)")
        sys.exit(130)
    except Exception:
        logger.exception("NEIS 보강 실행 중 오류 발생")
        sys.exit(1)

    logger.info("NEIS 데이터 보강 완료")


if __name__ == "__main__":
    main()
