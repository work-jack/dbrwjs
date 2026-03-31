"""
Database handler for the crawling pipeline.

Provides upsert functionality for academy records, including
category and image relationship management.
Uses asyncpg for direct PostgreSQL access (same pattern as seed.py).
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Literal

import asyncpg

from crawlers.schemas import NormalizedAcademy
from crawlers.services.deduplicator import compute_dedup_key, compute_source_hash, find_duplicate

logger = logging.getLogger(__name__)

_SENTINEL = object()  # sentinel to distinguish "not provided" from None

UpsertResult = Literal["inserted", "updated", "skipped", "merged"]


async def get_connection(database_url: str) -> asyncpg.Connection:
    """Create a new database connection."""
    return await asyncpg.connect(database_url)


async def _get_category_slug_map(conn: asyncpg.Connection) -> dict[str, int]:
    """Build a slug -> category_id mapping."""
    rows = await conn.fetch("SELECT id, slug FROM categories WHERE is_active = true")
    return {row["slug"]: row["id"] for row in rows}


async def _upsert_academy_categories(
    conn: asyncpg.Connection,
    academy_id: uuid.UUID,
    category_slugs: list[str],
    slug_to_id: dict[str, int],
) -> None:
    """
    Sync academy-category relationships.

    Removes existing mappings and inserts the new set.
    """
    now = datetime.now(timezone.utc)

    # Delete existing category mappings
    await conn.execute(
        "DELETE FROM academy_categories WHERE academy_id = $1",
        academy_id,
    )

    # Insert new mappings
    for slug in category_slugs:
        cat_id = slug_to_id.get(slug)
        if cat_id is None:
            logger.warning("Unknown category slug '%s', skipping", slug)
            continue
        await conn.execute(
            """
            INSERT INTO academy_categories (academy_id, category_id, created_at)
            VALUES ($1, $2, $3)
            ON CONFLICT (academy_id, category_id) DO NOTHING
            """,
            academy_id,
            cat_id,
            now,
        )


async def _upsert_academy_images(
    conn: asyncpg.Connection,
    academy_id: uuid.UUID,
    image_urls: list[str],
) -> None:
    """
    Sync academy images.

    Removes existing images and inserts the new set with sort order.
    """
    now = datetime.now(timezone.utc)

    # Delete existing images
    await conn.execute(
        "DELETE FROM academy_images WHERE academy_id = $1",
        academy_id,
    )

    # Insert new images
    for idx, url in enumerate(image_urls):
        await conn.execute(
            """
            INSERT INTO academy_images (id, academy_id, image_url, sort_order, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $5)
            """,
            uuid.uuid4(),
            academy_id,
            url,
            idx,
            now,
        )


async def upsert(
    conn: asyncpg.Connection,
    academy: NormalizedAcademy,
    source_hash: str,
    source_name: str,
    *,
    trust_score: int = 0,
    status_override: str | None = None,
    slug_to_id: dict[str, int] | None = None,
    duplicate: dict | None = _SENTINEL,
) -> UpsertResult:
    """
    Upsert an academy record into the database.

    Logic:
    1. Check source_url -> same record, compare hash
    2. Check dedup_key -> same academy from different source
    3. Check phone -> potential match
    4. No match -> insert new

    Args:
        conn: Database connection.
        academy: Normalized academy data.
        source_hash: SHA-256 hash of the raw source data.
        source_name: Name of the crawling source.
        slug_to_id: Pre-fetched category slug-to-id map (avoids repeated DB query).
        duplicate: Pre-fetched duplicate check result. Pass None for no duplicate,
                   or omit to let upsert query it.

    Returns:
        One of 'inserted', 'updated', 'skipped', or 'merged'.
    """
    if slug_to_id is None:
        slug_to_id = await _get_category_slug_map(conn)
    now = datetime.now(timezone.utc)

    # Check for duplicates (use pre-fetched result if provided)
    if duplicate is _SENTINEL:
        duplicate = await find_duplicate(conn, academy)

    if duplicate is not None:
        existing_id = duplicate["id"]
        match_type = duplicate["match_type"]

        # Same source_url: check if data changed
        if match_type == "source_url":
            if duplicate.get("source_hash") == source_hash:
                logger.debug("Skipping unchanged record: %s", academy.name)
                return "skipped"

            # Data changed: update (wrapped in transaction)
            async with conn.transaction():
                await _update_academy(
                    conn, existing_id, academy, source_hash, now,
                    trust_score=trust_score,
                    status_override=status_override,
                    source_name=source_name,
                )
                await _upsert_academy_categories(
                    conn, existing_id, academy.category_slugs, slug_to_id
                )
                if academy.image_urls:
                    await _upsert_academy_images(conn, existing_id, academy.image_urls)
            logger.info("Updated academy: %s (source_url match)", academy.name)
            return "updated"

        # Different source but same academy: merge (wrapped in transaction)
        if match_type in ("dedup_key", "phone"):
            async with conn.transaction():
                await _merge_academy(
                    conn, existing_id, academy, source_hash, source_name, now,
                    trust_score=trust_score,
                    status_override=status_override,
                )
                await _upsert_academy_categories(
                    conn, existing_id, academy.category_slugs, slug_to_id
                )
                if academy.image_urls:
                    await _upsert_academy_images(conn, existing_id, academy.image_urls)
            logger.info(
                "Merged academy: %s (match_type=%s)", academy.name, match_type
            )
            return "merged"

    # No duplicate: insert new (wrapped in transaction)
    academy_id = uuid.uuid4()
    status = status_override or "active"
    async with conn.transaction():
        await _insert_academy(
            conn, academy_id, academy, source_hash, source_name, now,
            trust_score=trust_score,
            status=status,
        )
        await _upsert_academy_categories(conn, academy_id, academy.category_slugs, slug_to_id)
        if academy.image_urls:
            await _upsert_academy_images(conn, academy_id, academy.image_urls)
        if academy.thumbnail_url is None and academy.image_urls:
            await conn.execute(
                "UPDATE academies SET thumbnail_url = $1 WHERE id = $2",
                academy.image_urls[0],
                academy_id,
            )
    logger.info("Inserted new academy: %s", academy.name)
    return "inserted"


async def _insert_academy(
    conn: asyncpg.Connection,
    academy_id: uuid.UUID,
    academy: NormalizedAcademy,
    source_hash: str,
    source_name: str,
    now: datetime,
    *,
    trust_score: int = 0,
    status: str = "active",
) -> None:
    """Insert a new academy record."""
    await conn.execute(
        """
        INSERT INTO academies (
            id, name, description, address, address_detail,
            region_depth1, region_depth2, region_depth3,
            latitude, longitude, phone, website,
            operating_hours, target_ages, capacity,
            age_min, age_max,
            cost_info, monthly_cost_min, monthly_cost_max,
            thumbnail_url, source, status,
            source_url, source_hash, source_names,
            trust_score, rating_avg, review_count, view_count, crawled_at,
            created_at, updated_at
        ) VALUES (
            $1, $2, $3, $4, $5,
            $6, $7, $8,
            $9, $10, $11, $12,
            $13, $14, $15,
            $16, $17,
            $18, $19, $20,
            $21, $22, $23,
            $24, $25, $26,
            $27, 0, 0, 0, $28,
            $29, $29
        )
        """,
        academy_id,
        academy.name,
        academy.description,
        academy.address,
        academy.address_detail,
        academy.region_depth1,
        academy.region_depth2,
        academy.region_depth3,
        academy.latitude or 0.0,
        academy.longitude or 0.0,
        academy.phone,
        academy.website,
        academy.operating_hours,
        academy.target_ages,
        academy.capacity,
        academy.age_min,
        academy.age_max,
        academy.cost_info,
        academy.monthly_cost_min,
        academy.monthly_cost_max,
        academy.thumbnail_url,
        "crawled",
        status,
        academy.source_url,
        source_hash,
        source_name,
        trust_score,
        now,
        now,
    )


async def _update_academy(
    conn: asyncpg.Connection,
    academy_id: uuid.UUID,
    academy: NormalizedAcademy,
    source_hash: str,
    now: datetime,
    *,
    trust_score: int = 0,
    status_override: str | None = None,
    source_name: str | None = None,
) -> None:
    """Update an existing academy record (same source)."""
    # Build updated source_names by appending current source
    updated_source_names: str | None = None
    if source_name:
        row = await conn.fetchrow(
            "SELECT source_names FROM academies WHERE id = $1", academy_id
        )
        existing = row["source_names"] if row and row["source_names"] else ""
        existing_set = {s for s in existing.split(",") if s}
        existing_set.add(source_name)
        updated_source_names = ",".join(sorted(existing_set))

    await conn.execute(
        """
        UPDATE academies SET
            name = $2,
            description = COALESCE($3, description),
            address = $4,
            address_detail = COALESCE($5, address_detail),
            region_depth1 = COALESCE($6, region_depth1),
            region_depth2 = COALESCE($7, region_depth2),
            region_depth3 = COALESCE($8, region_depth3),
            latitude = CASE WHEN $9 != 0 THEN $9 ELSE latitude END,
            longitude = CASE WHEN $10 != 0 THEN $10 ELSE longitude END,
            phone = COALESCE($11, phone),
            website = COALESCE($12, website),
            operating_hours = COALESCE($13, operating_hours),
            target_ages = COALESCE($14, target_ages),
            capacity = COALESCE($15, capacity),
            age_min = COALESCE($16, age_min),
            age_max = COALESCE($17, age_max),
            cost_info = COALESCE($18, cost_info),
            monthly_cost_min = COALESCE($19, monthly_cost_min),
            monthly_cost_max = COALESCE($20, monthly_cost_max),
            thumbnail_url = COALESCE($21, thumbnail_url),
            source_hash = $22,
            crawled_at = $23,
            updated_at = $23,
            trust_score = GREATEST(trust_score, $24),
            status = COALESCE($25, status),
            source_names = COALESCE($26, source_names)
        WHERE id = $1
        """,
        academy_id,
        academy.name,
        academy.description,
        academy.address,
        academy.address_detail,
        academy.region_depth1,
        academy.region_depth2,
        academy.region_depth3,
        academy.latitude or 0.0,
        academy.longitude or 0.0,
        academy.phone,
        academy.website,
        academy.operating_hours,
        academy.target_ages,
        academy.capacity,
        academy.age_min,
        academy.age_max,
        academy.cost_info,
        academy.monthly_cost_min,
        academy.monthly_cost_max,
        academy.thumbnail_url,
        source_hash,
        now,
        trust_score,
        status_override,
        updated_source_names,
    )


async def _merge_academy(
    conn: asyncpg.Connection,
    academy_id: uuid.UUID,
    academy: NormalizedAcademy,
    source_hash: str,
    source_name: str,
    now: datetime,
    *,
    trust_score: int = 0,
    status_override: str | None = None,
) -> None:
    """
    Merge data from a different source into an existing record.

    Uses COALESCE to fill in missing fields without overwriting existing data.
    Appends the new source_name to the comma-separated source_names field.
    """
    # Build updated source_names by appending current source
    row = await conn.fetchrow(
        "SELECT source_names FROM academies WHERE id = $1", academy_id
    )
    existing = row["source_names"] if row and row["source_names"] else ""
    existing_set = {s for s in existing.split(",") if s}
    existing_set.add(source_name)
    updated_source_names = ",".join(sorted(existing_set))

    await conn.execute(
        """
        UPDATE academies SET
            description = COALESCE(description, $2),
            address_detail = COALESCE(address_detail, $3),
            region_depth1 = COALESCE(region_depth1, $4),
            region_depth2 = COALESCE(region_depth2, $5),
            region_depth3 = COALESCE(region_depth3, $6),
            latitude = CASE WHEN latitude = 0 AND $7 != 0 THEN $7 ELSE latitude END,
            longitude = CASE WHEN longitude = 0 AND $8 != 0 THEN $8 ELSE longitude END,
            phone = COALESCE(phone, $9),
            website = COALESCE(website, $10),
            operating_hours = COALESCE(operating_hours, $11),
            target_ages = COALESCE(target_ages, $12),
            capacity = COALESCE(capacity, $13),
            age_min = COALESCE(age_min, $14),
            age_max = COALESCE(age_max, $15),
            cost_info = COALESCE(cost_info, $16),
            monthly_cost_min = COALESCE(monthly_cost_min, $17),
            monthly_cost_max = COALESCE(monthly_cost_max, $18),
            thumbnail_url = COALESCE(thumbnail_url, $19),
            source_hash = $20,
            crawled_at = $21,
            updated_at = $21,
            trust_score = GREATEST(trust_score, $22),
            status = COALESCE($23, status),
            source_names = $24
        WHERE id = $1
        """,
        academy_id,
        academy.description,
        academy.address_detail,
        academy.region_depth1,
        academy.region_depth2,
        academy.region_depth3,
        academy.latitude or 0.0,
        academy.longitude or 0.0,
        academy.phone,
        academy.website,
        academy.operating_hours,
        academy.target_ages,
        academy.capacity,
        academy.age_min,
        academy.age_max,
        academy.cost_info,
        academy.monthly_cost_min,
        academy.monthly_cost_max,
        academy.thumbnail_url,
        source_hash,
        now,
        trust_score,
        status_override,
        updated_source_names,
    )
