"""
Deduplication service.

Provides functions to normalize academy names, compute deduplication keys
and source hashes, and check for duplicate records in the database.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata

import asyncpg

from crawlers.schemas import NormalizedAcademy

logger = logging.getLogger(__name__)

# Common suffixes to standardize
_SUFFIX_MAP: dict[str, str] = {
    "학원": "학원",
    "교습소": "교습소",
    "스쿨": "스쿨",
    "아카데미": "아카데미",
    "센터": "센터",
    "교실": "교실",
    "스튜디오": "스튜디오",
}

# Characters to strip during normalization
_RE_SPECIAL_CHARS = re.compile(r"[^\w가-힣a-zA-Z0-9]")
_RE_WHITESPACE = re.compile(r"\s+")


def normalize_name(name: str) -> str:
    """
    Normalize an academy name for deduplication comparison.

    - Strips whitespace and special characters
    - Applies Unicode NFC normalization
    - Lowercases Latin characters

    Args:
        name: Raw academy name.

    Returns:
        Normalized name string.

    Examples:
        >>> normalize_name("강남  엘리트 수학학원 ")
        '강남엘리트수학학원'
        >>> normalize_name("(주)ABC 학원")
        '주abc학원'
    """
    if not name:
        return ""

    # Unicode normalization
    normalized = unicodedata.normalize("NFC", name)

    # Lowercase Latin characters
    normalized = normalized.lower()

    # Remove special characters (keep Korean, alphanumeric)
    normalized = _RE_SPECIAL_CHARS.sub("", normalized)

    # Remove all whitespace
    normalized = _RE_WHITESPACE.sub("", normalized)

    return normalized


def normalize_address(address: str) -> str:
    """
    Normalize an address for deduplication comparison.

    Args:
        address: Raw address string.

    Returns:
        Normalized address string.
    """
    if not address:
        return ""

    normalized = unicodedata.normalize("NFC", address)
    normalized = normalized.lower()
    normalized = _RE_SPECIAL_CHARS.sub("", normalized)
    normalized = _RE_WHITESPACE.sub("", normalized)

    return normalized


def compute_dedup_key(name: str, address: str) -> str:
    """
    Compute a deduplication key from name and address.

    Args:
        name: Academy name.
        address: Academy address.

    Returns:
        Dedup key string (normalized name + "|" + normalized address).
    """
    return f"{normalize_name(name)}|{normalize_address(address)}"


def compute_source_hash(raw_data: dict) -> str:
    """
    Compute a SHA-256 hash of raw source data for change detection.

    The data is sorted by key to ensure consistent hashing regardless
    of key order.

    Args:
        raw_data: Raw data dictionary from the source.

    Returns:
        Hex-encoded SHA-256 hash string (64 characters).
    """
    serialized = json.dumps(raw_data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


async def find_duplicate(
    conn: asyncpg.Connection,
    academy: NormalizedAcademy,
) -> dict | None:
    """
    Check for existing duplicate records in the database.

    Checks in order:
    1. source_url match (exact same record)
    2. Dedup key match (normalized name + address)
    3. Phone number match (within same region)

    Args:
        conn: Database connection.
        academy: Normalized academy to check.

    Returns:
        Dict with 'id', 'source_url', 'source_hash', and 'match_type'
        if a duplicate is found, otherwise None.
    """
    # 1. Check by source_url
    if academy.source_url:
        row = await conn.fetchrow(
            "SELECT id, source_url, source_hash FROM academies WHERE source_url = $1",
            academy.source_url,
        )
        if row:
            return {
                "id": row["id"],
                "source_url": row["source_url"],
                "source_hash": row["source_hash"],
                "match_type": "source_url",
            }

    # 2. Check by dedup key (normalized name + address)
    # Use SQL filtering to narrow candidates instead of loading all records.
    # Search by name (exact or LIKE) within the same region for efficiency.
    norm_name = normalize_name(academy.name)
    dedup_key = compute_dedup_key(academy.name, academy.address)

    query = """
        SELECT id, name, address, source_url, source_hash
        FROM academies
        WHERE status != 'deleted'
          AND name ILIKE $1
    """
    params: list = [f"%{academy.name[:4]}%"]

    if academy.region_depth2:
        query += " AND region_depth2 = $2"
        params.append(academy.region_depth2)

    rows = await conn.fetch(query, *params)
    for row in rows:
        existing_key = compute_dedup_key(row["name"], row["address"])
        if existing_key == dedup_key:
            return {
                "id": row["id"],
                "source_url": row["source_url"],
                "source_hash": row["source_hash"],
                "match_type": "dedup_key",
            }

    # 3. Check by phone number (within same region)
    if academy.phone and academy.region_depth2:
        row = await conn.fetchrow(
            """
            SELECT id, source_url, source_hash
            FROM academies
            WHERE phone = $1
              AND region_depth2 = $2
              AND status != 'deleted'
            LIMIT 1
            """,
            academy.phone,
            academy.region_depth2,
        )
        if row:
            return {
                "id": row["id"],
                "source_url": row["source_url"],
                "source_hash": row["source_hash"],
                "match_type": "phone",
            }

    return None
