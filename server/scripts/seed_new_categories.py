"""
Insert new infant/toddler categories into the database.

Usage:
    cd server && uv run python scripts/seed_new_categories.py
"""

import asyncio
from datetime import datetime, timezone

import asyncpg

DATABASE_URL = "postgresql://yukjeon:yukjeon_dev@localhost:5434/yukjeon"

NEW_CATEGORIES = [
    {"name": "발달센터", "slug": "development_center", "description": "발달센터 및 발달지원", "sort_order": 12},
    {"name": "놀이교실", "slug": "play_class", "description": "놀이교실 및 놀이수업", "sort_order": 13},
    {"name": "감각통합", "slug": "sensory", "description": "감각통합 치료 및 교육", "sort_order": 14},
    {"name": "영유아체육", "slug": "infant_physical", "description": "영유아 전문 체육", "sort_order": 15},
]


async def main() -> None:
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        now = datetime.now(timezone.utc)
        inserted = 0
        for cat in NEW_CATEGORIES:
            # Skip if already exists
            existing = await conn.fetchval(
                "SELECT id FROM categories WHERE slug = $1", cat["slug"]
            )
            if existing:
                print(f"  Skipping '{cat['slug']}' (already exists)")
                continue

            await conn.execute(
                """
                INSERT INTO categories (name, slug, description, sort_order, is_active, created_at, updated_at)
                VALUES ($1, $2, $3, $4, true, $5, $5)
                """,
                cat["name"],
                cat["slug"],
                cat["description"],
                cat["sort_order"],
                now,
            )
            inserted += 1
            print(f"  Inserted '{cat['name']}' ({cat['slug']})")

        print(f"\nDone. Inserted {inserted} new categories.")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
