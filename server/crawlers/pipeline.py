"""
Main crawling pipeline orchestrator.

Takes a crawler instance, processes each record through the full pipeline:
crawl -> enrich -> normalize -> validate -> deduplicate -> upsert.

Compatible with crawlers that return list[NormalizedAcademy] from crawl().
"""

from __future__ import annotations

import logging

import asyncpg

from crawlers.config import get_database_url
from crawlers.db import _get_category_slug_map, get_connection, upsert
from crawlers.parsers.address import parse_address
from crawlers.parsers.category import map_categories
from crawlers.parsers.cost import extract_cost
from crawlers.parsers.phone import normalize_phone
from crawlers.schemas import CrawlStats, NormalizedAcademy
from crawlers.services.deduplicator import compute_source_hash, find_duplicate
from crawlers.services.geocoder import KakaoGeocoder
from crawlers.services.trust_scorer import TrustScorer

logger = logging.getLogger(__name__)


async def run_pipeline(
    crawler,
    *,
    region: str | None = None,
    database_url: str | None = None,
    enable_geocoding: bool = True,
) -> CrawlStats:
    """
    Run the full crawling pipeline for a given crawler.

    The crawler must have:
    - source_name: str attribute
    - crawl() -> list[NormalizedAcademy] async method

    Pipeline steps per record:
    1. Enrich address (parse region components)
    2. Geocode address (if coordinates missing)
    3. Normalize phone number
    4. Map categories
    5. Extract cost
    6. Validate required fields
    7. Compute source hash
    8. Calculate trust score
    9. Upsert to database

    Args:
        crawler: A crawler instance with source_name and async crawl() method.
        region: Optional region filter (unused here; pass to crawler constructor).
        database_url: Database connection URL (defaults to config).
        enable_geocoding: Whether to geocode addresses (disable for testing).

    Returns:
        CrawlStats with the results of the crawl run.
    """
    stats = CrawlStats(source=crawler.source_name)
    db_url = database_url or get_database_url()
    trust_scorer = TrustScorer()

    geocoder: KakaoGeocoder | None = None
    if enable_geocoding:
        try:
            geocoder = KakaoGeocoder()
        except EnvironmentError:
            logger.warning(
                "KAKAO_REST_API_KEY not set; geocoding disabled for this run"
            )

    conn: asyncpg.Connection | None = None

    try:
        conn = await get_connection(db_url)
        logger.info("Starting pipeline for source: %s", crawler.source_name)

        # Pre-fetch category slug map once (avoid per-record DB query)
        slug_to_id = await _get_category_slug_map(conn)

        # Crawlers return list[NormalizedAcademy]
        academies = await crawler.crawl()
        stats.total_fetched = len(academies)

        for academy in academies:
            try:
                # Step 1: Enrich address
                academy = _enrich_address(academy)

                # Step 2: Geocode
                geocode_result: tuple[float, float] | None = None
                if geocoder and academy.latitude is None and academy.longitude is None:
                    geocode_result = await geocoder.geocode(academy.address)
                    if geocode_result:
                        lat, lng = geocode_result
                        academy = academy.model_copy(
                            update={"latitude": lat, "longitude": lng}
                        )
                elif academy.latitude and academy.longitude:
                    # Already has coordinates; treat as successful geocode
                    geocode_result = (academy.latitude, academy.longitude)

                # Step 3: Normalize phone
                academy = _normalize_phone(academy)

                # Step 4: Map categories
                academy = _map_categories(academy)

                # Step 5: Extract cost
                academy = _extract_cost(academy)

                # Step 6: Validate
                if not _validate(academy):
                    stats.validation_failed += 1
                    continue

                # Step 7: Compute source hash
                source_hash = compute_source_hash(academy.raw_data)

                # Step 8: Look up existing sources for trust scoring
                existing_sources: list[str] = []
                duplicate = await find_duplicate(conn, academy)
                if duplicate is not None:
                    row = await conn.fetchrow(
                        "SELECT source_names FROM academies WHERE id = $1",
                        duplicate["id"],
                    )
                    if row and row["source_names"]:
                        existing_sources = [
                            s for s in row["source_names"].split(",") if s
                        ]

                # Step 8.5: Calculate trust score
                trust_score = await trust_scorer.calculate(
                    academy=academy,
                    source_name=crawler.source_name,
                    existing_sources=existing_sources,
                    geocode_result=geocode_result,
                    business_status=None,
                )
                status = trust_scorer.determine_status(trust_score)

                # Track trust score stats
                stats.trust_score_sum += trust_score
                stats.trust_score_count += 1

                # Step 9: Upsert (pass duplicate and slug_to_id to avoid repeated DB queries)
                result = await upsert(
                    conn,
                    academy,
                    source_hash,
                    crawler.source_name,
                    trust_score=trust_score,
                    status_override=status,
                    slug_to_id=slug_to_id,
                    duplicate=duplicate,
                )

                if result == "inserted":
                    stats.inserted += 1
                elif result == "updated":
                    stats.updated += 1
                elif result == "skipped":
                    stats.skipped += 1
                elif result == "merged":
                    stats.merged += 1

            except Exception:
                stats.errors += 1
                logger.exception(
                    "Error processing record '%s' from %s",
                    academy.name,
                    crawler.source_name,
                )

        logger.info("Pipeline complete: %s", stats.summary())

    except Exception:
        logger.exception("Fatal pipeline error for source: %s", crawler.source_name)
        raise

    finally:
        if geocoder:
            await geocoder.close()
        if conn:
            await conn.close()

    return stats


def _enrich_address(academy: NormalizedAcademy) -> NormalizedAcademy:
    """Fill in region depth fields from the address if missing."""
    if academy.region_depth1 and academy.region_depth2:
        return academy

    parsed = parse_address(academy.address)

    return academy.model_copy(
        update={
            "region_depth1": academy.region_depth1 or parsed.region_depth1,
            "region_depth2": academy.region_depth2 or parsed.region_depth2,
            "region_depth3": academy.region_depth3 or parsed.region_depth3,
        }
    )


def _normalize_phone(academy: NormalizedAcademy) -> NormalizedAcademy:
    """Normalize the phone number."""
    normalized = normalize_phone(academy.phone)
    if normalized != academy.phone:
        return academy.model_copy(update={"phone": normalized})
    return academy


def _map_categories(academy: NormalizedAcademy) -> NormalizedAcademy:
    """Map raw categories to slugs if not already set."""
    if academy.category_slugs:
        return academy

    slugs = map_categories(academy.raw_categories, academy_name=academy.name)
    return academy.model_copy(update={"category_slugs": slugs})


def _extract_cost(academy: NormalizedAcademy) -> NormalizedAcademy:
    """Extract cost min/max from cost_info text if not already set."""
    if academy.monthly_cost_min is not None or academy.monthly_cost_max is not None:
        return academy

    if not academy.cost_info:
        return academy

    cost_min, cost_max = extract_cost(academy.cost_info)
    return academy.model_copy(
        update={
            "monthly_cost_min": cost_min,
            "monthly_cost_max": cost_max,
        }
    )


def _validate(academy: NormalizedAcademy) -> bool:
    """
    Validate that an academy record has the minimum required fields.

    Required: name, address.
    """
    if not academy.name or not academy.name.strip():
        logger.warning("Validation failed: empty name")
        return False

    if not academy.address or not academy.address.strip():
        logger.warning("Validation failed: empty address for '%s'", academy.name)
        return False

    return True
