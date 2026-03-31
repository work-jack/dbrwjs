"""
Crawling scheduler using APScheduler.

Schedule:
- 카카오/네이버 증분 크롤링: 매주 일요일 새벽 3시
- 영업상태 검증: 매월 1일 새벽 1시
"""

import asyncio
import logging
import os
import resource

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

# Only 1 crawl at a time to protect API server resources
CRAWL_SEMAPHORE = asyncio.Semaphore(1)
# 2 minutes per region max
REGION_TIMEOUT = 120

# 전국 40개 지역 목록
REGIONS = [
    "서울특별시", "성남시", "용인시", "고양시", "부천시", "안양시", "안산시",
    "수원시", "화성시", "오산시", "평택시", "시흥시", "파주시", "김포시",
    "광명시", "하남시", "광주시", "인천광역시",
    "부산광역시", "대구광역시", "대전광역시", "광주광역시", "울산광역시", "세종특별자치시",
    "천안시", "청주시", "아산시",
    "창원시", "김해시", "포항시", "구미시", "경주시",
    "전주시", "순천시", "목포시",
    "춘천시", "원주시", "강릉시",
    "제주시", "서귀포시",
]


def _log_memory(label: str) -> None:
    """Log current RSS memory usage."""
    usage = resource.getrusage(resource.RUSAGE_SELF)
    rss_mb = usage.ru_maxrss / 1024  # Linux: ru_maxrss is in KB
    logger.info(f"[메모리] {label}: RSS={rss_mb:.1f}MB")


async def weekly_crawl_job():
    """주간 크롤링 -- 카카오+네이버 전 지역 (세마포어 + 타임아웃 보호)"""
    async with CRAWL_SEMAPHORE:
        _log_memory("크롤링 시작 전")
        logger.info("=== 주간 자동 크롤링 시작 ===")
        try:
            from crawlers.sources.kakao import KakaoCrawler
            from crawlers.sources.naver import NaverCrawler
            from crawlers.pipeline import run_pipeline
            from app.config import settings

            # Kakao
            kakao_key = settings.KAKAO_REST_API_KEY or settings.KAKAO_CLIENT_SECRET
            if kakao_key:
                for region in REGIONS:
                    try:
                        crawler = KakaoCrawler(api_key=kakao_key, regions=[region])
                        stats = await asyncio.wait_for(
                            run_pipeline(crawler), timeout=REGION_TIMEOUT
                        )
                        logger.info(f"[kakao/{region}] {stats.summary()}")
                    except asyncio.TimeoutError:
                        logger.warning(
                            f"[kakao/{region}] 크롤링 타임아웃 (>{REGION_TIMEOUT}s), 건너뜀"
                        )
                    except Exception as e:
                        logger.error(f"[kakao/{region}] 실패: {e}")

            # Naver
            naver_id = settings.NAVER_CLIENT_ID
            naver_secret = settings.NAVER_CLIENT_SECRET
            if naver_id and naver_secret:
                for region in REGIONS:
                    try:
                        crawler = NaverCrawler(
                            client_id=naver_id,
                            client_secret=naver_secret,
                            regions=[region],
                        )
                        stats = await asyncio.wait_for(
                            run_pipeline(crawler), timeout=REGION_TIMEOUT
                        )
                        logger.info(f"[naver/{region}] {stats.summary()}")
                    except asyncio.TimeoutError:
                        logger.warning(
                            f"[naver/{region}] 크롤링 타임아웃 (>{REGION_TIMEOUT}s), 건너뜀"
                        )
                    except Exception as e:
                        logger.error(f"[naver/{region}] 실패: {e}")

            logger.info("=== 주간 자동 크롤링 완료 ===")
        except Exception as e:
            logger.error(f"주간 크롤링 전체 실패: {e}")
        finally:
            _log_memory("크롤링 완료 후")


def get_scheduler_status() -> dict:
    """Return scheduler status and job information."""
    jobs = []
    for job in scheduler.get_jobs():
        next_run = job.next_run_time
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run_time": next_run.isoformat() if next_run else None,
            "trigger": str(job.trigger),
        })
    return {
        "running": scheduler.running,
        "jobs": jobs,
    }


def init_scheduler():
    """Initialize and start the scheduler."""
    # 매주 일요일 새벽 3시 (KST)
    scheduler.add_job(
        weekly_crawl_job,
        CronTrigger(day_of_week="sun", hour=3, minute=0),
        id="weekly_crawl",
        name="주간 크롤링 (카카오+네이버)",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("크롤링 스케줄러 시작됨 -- 매주 일요일 03:00 실행")


def shutdown_scheduler():
    """Shutdown the scheduler gracefully."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("크롤링 스케줄러 종료됨")
