"""
경쟁 플랫폼 데이터 보강 CLI 실행기.

기존 학원 데이터에 운영시간/체험수업/셔틀 정보를 추가한다.

Usage:
    cd server && uv run python -m crawlers.competitor_runner --limit 100
    cd server && uv run python -m crawlers.competitor_runner --region 서울
    cd server && uv run python -m crawlers.competitor_runner --limit 50 --log-level DEBUG
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
import uuid as uuid_mod
from typing import Any

import asyncpg
import httpx

from crawlers.sources.competitor_enricher import (
    CompetitorEnricher,
    EnrichStats,
)

logger = logging.getLogger("crawlers.competitor_runner")

# DB URL (same as crawlers.config)
DATABASE_URL = "postgresql://yukjeon:yukjeon_dev@localhost:5434/yukjeon"


def _get_db_url() -> str:
    """설정에서 DB URL을 가져온다."""
    try:
        from app.config import settings

        return settings.CRAWL_DATABASE_URL
    except Exception:
        return DATABASE_URL


async def _fetch_academies(
    conn: asyncpg.Connection,
    region: str | None,
    limit: int | None,
) -> list[dict[str, Any]]:
    """보강이 필요한 학원 목록을 가져온다.

    operating_hours, has_trial_class, has_shuttle 중 하나라도 NULL/false인 학원을 우선 반환한다.
    """
    conditions = ["status != 'deleted'"]
    params: list[Any] = []
    param_idx = 1

    if region:
        conditions.append(f"region_depth1 LIKE ${param_idx}")
        params.append(f"%{region}%")
        param_idx += 1

    # NULL 필드가 있는 학원 우선
    where = " AND ".join(conditions)
    order = """
        CASE
            WHEN operating_hours IS NULL THEN 0
            WHEN has_trial_class = false THEN 1
            WHEN has_shuttle = false THEN 2
            ELSE 3
        END ASC,
        updated_at ASC
    """

    limit_clause = f"LIMIT ${param_idx}" if limit else ""
    if limit:
        params.append(limit)

    sql = f"""
        SELECT id, name, address
        FROM academies
        WHERE {where}
        ORDER BY {order}
        {limit_clause}
    """

    rows = await conn.fetch(sql, *params)
    return [dict(r) for r in rows]


async def _update_academy(
    conn: asyncpg.Connection,
    academy_id: uuid_mod.UUID,
    operating_hours: str | None,
    has_trial_class: bool | None,
    has_shuttle: bool | None,
    stats: EnrichStats,
) -> bool:
    """보강 데이터로 학원 레코드를 업데이트한다. NULL 필드만 업데이트한다."""
    # 현재 값 확인
    row = await conn.fetchrow(
        """
        SELECT operating_hours, has_trial_class, has_shuttle, source_names
        FROM academies WHERE id = $1
        """,
        academy_id,
    )
    if row is None:
        return False

    updates: list[str] = []
    params: list[Any] = []
    param_idx = 2  # $1 = academy_id

    if operating_hours and row["operating_hours"] is None:
        updates.append(f"operating_hours = ${param_idx}")
        params.append(operating_hours)
        param_idx += 1
        stats.updated_hours += 1

    if has_trial_class is True and row["has_trial_class"] is False:
        updates.append(f"has_trial_class = ${param_idx}")
        params.append(True)
        param_idx += 1
        stats.updated_trial += 1

    if has_shuttle is True and row["has_shuttle"] is False:
        updates.append(f"has_shuttle = ${param_idx}")
        params.append(True)
        param_idx += 1
        stats.updated_shuttle += 1

    if not updates:
        return False

    updates.append("updated_at = NOW()")

    sql = f"UPDATE academies SET {', '.join(updates)} WHERE id = $1"
    await conn.execute(sql, academy_id, *params)

    # source_names에 competitor_enricher 추가
    existing_names = row["source_names"] or ""
    name_set = {s for s in existing_names.split(",") if s}
    if "competitor" not in name_set:
        name_set.add("competitor")
        await conn.execute(
            "UPDATE academies SET source_names = $1 WHERE id = $2",
            ",".join(sorted(name_set)),
            academy_id,
        )

    return True


async def _run(region: str | None, limit: int | None) -> None:
    """보강 작업을 실행한다."""
    db_url = _get_db_url()
    conn = await asyncpg.connect(db_url)
    stats = EnrichStats()

    try:
        # 보강 대상 학원 목록 가져오기
        academies = await _fetch_academies(conn, region, limit)
        stats.total = len(academies)
        logger.info("보강 대상 학원: %d건", stats.total)

        if not academies:
            logger.info("보강할 학원이 없습니다.")
            return

        enricher = CompetitorEnricher()

        async with httpx.AsyncClient() as client:
            # robots.txt 확인
            await enricher.check_robots_txt(client)

            if (
                not enricher.site_status.learns_available
                and not enricher.site_status.findew_available
            ):
                logger.error("모든 경쟁 사이트가 차단됨 -- 중단")
                return

            for i, academy in enumerate(academies, 1):
                academy_id = academy["id"]
                name = academy["name"]
                address = academy["address"]

                logger.info(
                    "[%d/%d] 검색: %s", i, stats.total, name
                )

                try:
                    result = await enricher.enrich_academy(client, name, address)
                    stats.searched += 1

                    if result.has_data:
                        updated = await _update_academy(
                            conn,
                            academy_id,
                            result.operating_hours,
                            result.has_trial_class,
                            result.has_shuttle,
                            stats,
                        )
                        if updated:
                            stats.enriched += 1
                            logger.info(
                                "  -> 보강 완료: hours=%s trial=%s shuttle=%s",
                                result.operating_hours,
                                result.has_trial_class,
                                result.has_shuttle,
                            )
                        else:
                            logger.debug("  -> 이미 데이터 있음, 건너뜀")
                    else:
                        logger.debug("  -> 데이터 없음")

                except Exception:
                    logger.exception("  -> 오류 발생 (%s)", name)
                    stats.errors += 1

                # 차단 감지 시 중단
                if (
                    not enricher.site_status.learns_available
                    and not enricher.site_status.findew_available
                ):
                    logger.warning("모든 사이트 차단 감지 -- 조기 중단")
                    stats.skipped_blocked = stats.total - i
                    break

    finally:
        await conn.close()

    _print_summary(stats)


def _print_summary(stats: EnrichStats) -> None:
    """결과 요약을 출력한다."""
    print("\n" + "=" * 60)
    print(" 경쟁 플랫폼 데이터 보강 결과")
    print("=" * 60)
    print(f"  대상 학원: {stats.total}건")
    print(f"  검색 완료: {stats.searched}건")
    print(f"  보강 완료: {stats.enriched}건")
    print(f"    - 운영시간: {stats.updated_hours}건")
    print(f"    - 체험수업: {stats.updated_trial}건")
    print(f"    - 셔틀: {stats.updated_shuttle}건")
    print(f"  오류: {stats.errors}건")
    if stats.skipped_blocked:
        print(f"  차단으로 건너뜀: {stats.skipped_blocked}건")
    if stats.searched > 0:
        print(f"  보강률: {stats.enriched / stats.searched * 100:.1f}%")
    print("=" * 60 + "\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(
        description="경쟁 플랫폼 데이터 기반 학원 정보 보강",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  uv run python -m crawlers.competitor_runner --limit 50\n"
            "  uv run python -m crawlers.competitor_runner --region 서울\n"
            "  uv run python -m crawlers.competitor_runner --region 서울 --limit 100\n"
        ),
    )
    parser.add_argument(
        "--region",
        type=str,
        default=None,
        help="대상 지역 (e.g., 서울, 강남)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="최대 처리 학원 수",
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

    logger.info("경쟁 플랫폼 데이터 보강 시작")

    try:
        asyncio.run(_run(args.region, args.limit))
    except KeyboardInterrupt:
        print("\n중단됨 (KeyboardInterrupt)")
        sys.exit(130)
    except Exception:
        logger.exception("보강 실행 중 오류 발생")
        sys.exit(1)

    logger.info("경쟁 플랫폼 데이터 보강 완료")


if __name__ == "__main__":
    main()
