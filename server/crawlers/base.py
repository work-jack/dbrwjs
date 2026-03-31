"""
Abstract base crawler.

All data-source crawlers should follow this interface.
The crawl() method returns a list of NormalizedAcademy records.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

from crawlers.schemas import CrawlStats, NormalizedAcademy

logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    """Base class for all crawling sources."""

    source_name: str
    stats: CrawlStats

    @abstractmethod
    async def crawl(self) -> list[NormalizedAcademy]:
        """
        Fetch and parse all records from the data source.

        Returns:
            List of NormalizedAcademy records.
        """
        ...  # pragma: no cover
