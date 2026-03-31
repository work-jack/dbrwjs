"""
Crawling pipeline data schemas.

Defines the normalized academy model and crawl statistics tracker
used across all crawling sources.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pydantic import BaseModel, Field


class NormalizedAcademy(BaseModel):
    """Normalized academy record produced by all crawlers."""

    name: str
    address: str
    address_detail: str | None = None
    region_depth1: str | None = None  # 시/도
    region_depth2: str | None = None  # 구/군
    region_depth3: str | None = None  # 동/읍/면
    latitude: float | None = None
    longitude: float | None = None
    phone: str | None = None
    website: str | None = None
    operating_hours: str | None = None
    target_ages: str | None = None
    capacity: str | None = None
    age_min: int | None = None
    age_max: int | None = None
    description: str | None = None
    cost_info: str | None = None
    monthly_cost_min: int | None = None
    monthly_cost_max: int | None = None
    thumbnail_url: str | None = None
    image_urls: list[str] = Field(default_factory=list)
    raw_categories: list[str] = Field(default_factory=list)
    category_slugs: list[str] = Field(default_factory=list)
    source_url: str | None = None
    source_identifier: str | None = None
    raw_data: dict = Field(default_factory=dict)
    trust_score: int = 0
    source_names: list[str] = Field(default_factory=list)


@dataclass
class CrawlStats:
    """Tracks statistics for a single crawl run."""

    source: str
    total_fetched: int = 0
    inserted: int = 0
    updated: int = 0
    skipped: int = 0
    merged: int = 0
    validation_failed: int = 0
    errors: int = 0
    trust_score_sum: int = 0
    trust_score_count: int = 0

    def summary(self) -> str:
        avg_score = (
            f"{self.trust_score_sum / self.trust_score_count:.1f}"
            if self.trust_score_count > 0
            else "N/A"
        )
        return (
            f"[{self.source}] fetched={self.total_fetched} "
            f"inserted={self.inserted} updated={self.updated} "
            f"skipped={self.skipped} merged={self.merged} "
            f"validation_failed={self.validation_failed} errors={self.errors} "
            f"avg_trust_score={avg_score}"
        )
