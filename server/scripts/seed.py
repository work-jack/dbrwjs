"""
Seed script for yukjeon database.
Inserts categories and sample academies in Seoul (강남구, 서초구, 송파구).

Usage:
    cd server && uv run python scripts/seed.py
"""

import asyncio
import uuid
from datetime import datetime, timezone

import asyncpg


DATABASE_URL = "postgresql://yukjeon:yukjeon_dev@localhost:5434/yukjeon"

# ──────────────────────────── Categories ────────────────────────────

CATEGORIES = [
    {"name": "예체능", "slug": "arts_sports", "description": "예술 및 체육 종합", "sort_order": 1},
    {"name": "언어/발달", "slug": "language_dev", "description": "언어 발달 및 치료", "sort_order": 2},
    {"name": "국어", "slug": "korean", "description": "국어 및 논술", "sort_order": 3},
    {"name": "수학", "slug": "math", "description": "수학 및 연산", "sort_order": 4},
    {"name": "영어", "slug": "english", "description": "영어 회화 및 문법", "sort_order": 5},
    {"name": "코딩", "slug": "coding", "description": "코딩 및 프로그래밍", "sort_order": 6},
    {"name": "과학", "slug": "science", "description": "과학 실험 및 탐구", "sort_order": 7},
    {"name": "음악", "slug": "music", "description": "피아노, 바이올린 등 음악", "sort_order": 8},
    {"name": "미술", "slug": "art", "description": "미술 및 공예", "sort_order": 9},
    {"name": "체육", "slug": "physical", "description": "체육 및 운동", "sort_order": 10},
    {"name": "기타", "slug": "etc", "description": "기타 교육", "sort_order": 11},
]

# ──────────────────────────── Academies ────────────────────────────

ACADEMIES = [
    {
        "name": "강남 엘리트 수학학원",
        "description": "초등·중등 수학 전문 학원. 개인별 맞춤 커리큘럼으로 수학적 사고력을 키워드립니다.",
        "address": "서울특별시 강남구 역삼동 823-4 강남빌딩 3층",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "역삼동",
        "latitude": 37.5007,
        "longitude": 127.0365,
        "phone": "02-555-1234",
        "operating_hours": "월~금 14:00~21:00, 토 09:00~17:00",
        "target_ages": "초등 3학년 ~ 중등 3학년",
        "age_min": 9,
        "age_max": 15,
        "monthly_cost_min": 250000,
        "monthly_cost_max": 400000,
        "cost_info": "월 25만원~40만원 (주 3회 기준)",
        "rating_avg": 4.5,
        "review_count": 42,
        "view_count": 1280,
        "category_slugs": ["math"],
    },
    {
        "name": "서초 브라이트 영어학원",
        "description": "원어민 강사진과 함께하는 영어 몰입 교육. 스피킹 중심의 실용 영어 프로그램.",
        "address": "서울특별시 서초구 서초동 1307-11 서초타워 5층",
        "region_depth1": "서울특별시",
        "region_depth2": "서초구",
        "region_depth3": "서초동",
        "latitude": 37.4920,
        "longitude": 127.0154,
        "phone": "02-521-5678",
        "operating_hours": "월~금 15:00~21:00, 토 10:00~16:00",
        "target_ages": "5세 ~ 초등 6학년",
        "age_min": 5,
        "age_max": 12,
        "monthly_cost_min": 300000,
        "monthly_cost_max": 500000,
        "cost_info": "월 30만원~50만원 (주 3회 기준)",
        "rating_avg": 4.7,
        "review_count": 67,
        "view_count": 2100,
        "category_slugs": ["english"],
    },
    {
        "name": "송파 꿈나무 미술학원",
        "description": "창의력과 표현력을 키우는 미술 교육. 수채화, 유화, 소묘, 디자인 등 다양한 프로그램.",
        "address": "서울특별시 송파구 잠실동 178-3 잠실빌딩 2층",
        "region_depth1": "서울특별시",
        "region_depth2": "송파구",
        "region_depth3": "잠실동",
        "latitude": 37.5133,
        "longitude": 127.1001,
        "phone": "02-412-9012",
        "operating_hours": "월~금 15:00~20:00, 토 10:00~17:00",
        "target_ages": "4세 ~ 초등 6학년",
        "age_min": 4,
        "age_max": 12,
        "monthly_cost_min": 150000,
        "monthly_cost_max": 250000,
        "cost_info": "월 15만원~25만원 (주 2회 기준)",
        "rating_avg": 4.3,
        "review_count": 35,
        "view_count": 890,
        "category_slugs": ["art", "arts_sports"],
    },
    {
        "name": "강남 코드캠프 코딩학원",
        "description": "초등학생을 위한 스크래치, 파이썬, 로봇 코딩 전문 교육기관.",
        "address": "서울특별시 강남구 대치동 890-23 대치센터 4층",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "대치동",
        "latitude": 37.4943,
        "longitude": 127.0622,
        "phone": "02-566-3456",
        "operating_hours": "월~금 14:00~20:00, 토 10:00~18:00",
        "target_ages": "초등 1학년 ~ 중등 3학년",
        "age_min": 7,
        "age_max": 15,
        "monthly_cost_min": 200000,
        "monthly_cost_max": 350000,
        "cost_info": "월 20만원~35만원 (주 2회 기준)",
        "rating_avg": 4.6,
        "review_count": 28,
        "view_count": 1540,
        "category_slugs": ["coding", "science"],
    },
    {
        "name": "서초 하모니 음악학원",
        "description": "피아노, 바이올린, 첼로, 플루트 등 클래식 악기 전문 레슨. 콩쿠르 입상 다수.",
        "address": "서울특별시 서초구 반포동 19-2 반포빌딩 3층",
        "region_depth1": "서울특별시",
        "region_depth2": "서초구",
        "region_depth3": "반포동",
        "latitude": 37.5082,
        "longitude": 126.9970,
        "phone": "02-534-7890",
        "operating_hours": "월~토 10:00~21:00",
        "target_ages": "5세 ~ 성인",
        "age_min": 5,
        "age_max": 18,
        "monthly_cost_min": 200000,
        "monthly_cost_max": 400000,
        "cost_info": "월 20만원~40만원 (주 2~3회)",
        "rating_avg": 4.8,
        "review_count": 53,
        "view_count": 1820,
        "category_slugs": ["music", "arts_sports"],
    },
    {
        "name": "송파 점프 체육관",
        "description": "유아 체능, 태권도, 수영, 체조 등 종합 체육 교육. 넓은 시설과 전문 코치진.",
        "address": "서울특별시 송파구 문정동 642-8 스포츠센터 B1",
        "region_depth1": "서울특별시",
        "region_depth2": "송파구",
        "region_depth3": "문정동",
        "latitude": 37.4856,
        "longitude": 127.1220,
        "phone": "02-403-2345",
        "operating_hours": "월~금 09:00~21:00, 토 09:00~18:00",
        "target_ages": "3세 ~ 초등 6학년",
        "age_min": 3,
        "age_max": 12,
        "monthly_cost_min": 100000,
        "monthly_cost_max": 200000,
        "cost_info": "월 10만원~20만원 (주 2~3회)",
        "rating_avg": 4.2,
        "review_count": 89,
        "view_count": 3200,
        "category_slugs": ["physical", "arts_sports"],
    },
    {
        "name": "강남 리딩파워 국어학원",
        "description": "독서 논술, 글쓰기, 독해력 향상 전문. 수능 국어 대비까지 체계적 커리큘럼.",
        "address": "서울특별시 강남구 삼성동 157-36 삼성빌딩 6층",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "삼성동",
        "latitude": 37.5095,
        "longitude": 127.0620,
        "phone": "02-545-6789",
        "operating_hours": "월~금 14:00~21:00",
        "target_ages": "초등 1학년 ~ 고등 3학년",
        "age_min": 7,
        "age_max": 18,
        "monthly_cost_min": 200000,
        "monthly_cost_max": 350000,
        "cost_info": "월 20만원~35만원 (주 2회 기준)",
        "rating_avg": 4.4,
        "review_count": 31,
        "view_count": 950,
        "category_slugs": ["korean"],
    },
    {
        "name": "서초 뉴턴 과학실험실",
        "description": "직접 실험하며 배우는 과학 교육. 생물, 화학, 물리 실험 중심의 흥미로운 수업.",
        "address": "서울특별시 서초구 양재동 275-3 양재빌딩 2층",
        "region_depth1": "서울특별시",
        "region_depth2": "서초구",
        "region_depth3": "양재동",
        "latitude": 37.4725,
        "longitude": 127.0402,
        "phone": "02-577-4567",
        "operating_hours": "월~금 15:00~20:00, 토 10:00~17:00",
        "target_ages": "초등 1학년 ~ 중등 3학년",
        "age_min": 7,
        "age_max": 15,
        "monthly_cost_min": 180000,
        "monthly_cost_max": 280000,
        "cost_info": "월 18만원~28만원 (주 1~2회)",
        "rating_avg": 4.1,
        "review_count": 22,
        "view_count": 720,
        "category_slugs": ["science"],
    },
    {
        "name": "송파 리틀스타 언어발달센터",
        "description": "유아 언어 발달, 언어 치료, 사회성 발달 프로그램 전문 센터.",
        "address": "서울특별시 송파구 가락동 93-7 가락타워 3층",
        "region_depth1": "서울특별시",
        "region_depth2": "송파구",
        "region_depth3": "가락동",
        "latitude": 37.4960,
        "longitude": 127.1185,
        "phone": "02-407-8901",
        "operating_hours": "월~금 09:00~18:00",
        "target_ages": "2세 ~ 7세",
        "age_min": 2,
        "age_max": 7,
        "monthly_cost_min": 300000,
        "monthly_cost_max": 500000,
        "cost_info": "월 30만원~50만원 (주 2~3회, 1:1 수업 포함)",
        "rating_avg": 4.9,
        "review_count": 18,
        "view_count": 620,
        "category_slugs": ["language_dev"],
    },
    {
        "name": "대치 수학의 정석 학원",
        "description": "대치동 명문 수학학원. 선행학습과 심화학습을 병행하는 체계적 수학 교육.",
        "address": "서울특별시 강남구 대치동 901-15 학원가 빌딩 7층",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "대치동",
        "latitude": 37.4948,
        "longitude": 127.0574,
        "phone": "02-561-1111",
        "operating_hours": "월~금 13:00~22:00, 토 09:00~18:00",
        "target_ages": "초등 4학년 ~ 고등 3학년",
        "age_min": 10,
        "age_max": 18,
        "monthly_cost_min": 350000,
        "monthly_cost_max": 600000,
        "cost_info": "월 35만원~60만원 (주 3~4회)",
        "rating_avg": 4.7,
        "review_count": 156,
        "view_count": 8500,
        "category_slugs": ["math"],
    },
    {
        "name": "강남 글로벌 영어학원",
        "description": "미국 교과서 기반 영어 수업. 리딩, 라이팅, 스피킹 통합 커리큘럼.",
        "address": "서울특별시 강남구 청담동 45-12 청담빌딩 4층",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "청담동",
        "latitude": 37.5193,
        "longitude": 127.0478,
        "phone": "02-517-2222",
        "operating_hours": "월~금 14:00~21:00, 토 09:00~15:00",
        "target_ages": "6세 ~ 중등 3학년",
        "age_min": 6,
        "age_max": 15,
        "monthly_cost_min": 400000,
        "monthly_cost_max": 700000,
        "cost_info": "월 40만원~70만원 (주 3~5회)",
        "rating_avg": 4.6,
        "review_count": 93,
        "view_count": 4200,
        "category_slugs": ["english"],
    },
    {
        "name": "서초 아이와 미술아틀리에",
        "description": "유아 감성 미술, 창작 미술 전문. 소규모 그룹 수업으로 개인 지도.",
        "address": "서울특별시 서초구 잠원동 68-5 잠원프라자 2층",
        "region_depth1": "서울특별시",
        "region_depth2": "서초구",
        "region_depth3": "잠원동",
        "latitude": 37.5148,
        "longitude": 127.0087,
        "phone": "02-596-3333",
        "operating_hours": "월~금 14:00~19:00, 토 10:00~16:00",
        "target_ages": "3세 ~ 초등 3학년",
        "age_min": 3,
        "age_max": 9,
        "monthly_cost_min": 180000,
        "monthly_cost_max": 280000,
        "cost_info": "월 18만원~28만원 (주 2회)",
        "rating_avg": 4.5,
        "review_count": 41,
        "view_count": 1350,
        "category_slugs": ["art", "arts_sports"],
    },
    {
        "name": "잠실 스마트 코딩교실",
        "description": "블록 코딩부터 텍스트 코딩까지. AI, 로봇, 앱 개발 등 미래형 코딩 교육.",
        "address": "서울특별시 송파구 잠실동 296-4 잠실센터 5층",
        "region_depth1": "서울특별시",
        "region_depth2": "송파구",
        "region_depth3": "잠실동",
        "latitude": 37.5105,
        "longitude": 127.0850,
        "phone": "02-425-4444",
        "operating_hours": "월~금 15:00~20:00, 토 10:00~17:00",
        "target_ages": "초등 1학년 ~ 고등 1학년",
        "age_min": 7,
        "age_max": 16,
        "monthly_cost_min": 220000,
        "monthly_cost_max": 380000,
        "cost_info": "월 22만원~38만원 (주 2회)",
        "rating_avg": 3.9,
        "review_count": 15,
        "view_count": 480,
        "category_slugs": ["coding"],
    },
    {
        "name": "강남 종합 스포츠클럽",
        "description": "수영, 축구, 농구, 발레, 태권도 등 다양한 스포츠 프로그램. 전문 코치진 운영.",
        "address": "서울특별시 강남구 도곡동 551-2 도곡스포츠센터",
        "region_depth1": "서울특별시",
        "region_depth2": "강남구",
        "region_depth3": "도곡동",
        "latitude": 37.4862,
        "longitude": 127.0365,
        "phone": "02-572-5555",
        "operating_hours": "월~토 06:00~22:00, 일 09:00~18:00",
        "target_ages": "4세 ~ 성인",
        "age_min": 4,
        "age_max": 18,
        "monthly_cost_min": 80000,
        "monthly_cost_max": 180000,
        "cost_info": "월 8만원~18만원 (종목별 상이)",
        "rating_avg": 4.3,
        "review_count": 124,
        "view_count": 5600,
        "category_slugs": ["physical", "arts_sports"],
    },
    {
        "name": "서초 피아노 뮤직스쿨",
        "description": "유아 피아노부터 전공 레슨까지. 1:1 개인 레슨 전문 음악학원.",
        "address": "서울특별시 서초구 방배동 786-12 방배빌딩 3층",
        "region_depth1": "서울특별시",
        "region_depth2": "서초구",
        "region_depth3": "방배동",
        "latitude": 37.4814,
        "longitude": 126.9910,
        "phone": "02-582-6666",
        "operating_hours": "월~토 10:00~21:00",
        "target_ages": "4세 ~ 성인",
        "age_min": 4,
        "age_max": 18,
        "monthly_cost_min": 160000,
        "monthly_cost_max": 320000,
        "cost_info": "월 16만원~32만원 (주 1~2회, 1:1 레슨)",
        "rating_avg": 3.8,
        "review_count": 27,
        "view_count": 780,
        "category_slugs": ["music"],
    },
]

# Placeholder image URLs for sample data
PLACEHOLDER_IMAGES = [
    "https://placehold.co/800x600/E8F5E9/2E7D32?text=Academy+1",
    "https://placehold.co/800x600/E3F2FD/1565C0?text=Academy+2",
    "https://placehold.co/800x600/FFF3E0/E65100?text=Academy+3",
]


async def seed() -> None:
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        # Check if data already exists
        count = await conn.fetchval("SELECT COUNT(*) FROM categories")
        if count > 0:
            print(f"Database already has {count} categories. Skipping seed.")
            return

        print("Seeding categories...")
        now = datetime.now(timezone.utc)
        for cat in CATEGORIES:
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
        print(f"  Inserted {len(CATEGORIES)} categories.")

        # Build slug -> id map
        rows = await conn.fetch("SELECT id, slug FROM categories")
        slug_to_id = {row["slug"]: row["id"] for row in rows}

        print("Seeding academies...")
        for i, acad in enumerate(ACADEMIES):
            academy_id = uuid.uuid4()
            await conn.execute(
                """
                INSERT INTO academies (
                    id, name, description, address, region_depth1, region_depth2, region_depth3,
                    latitude, longitude, phone, operating_hours, target_ages,
                    age_min, age_max, monthly_cost_min, monthly_cost_max, cost_info,
                    source, status, rating_avg, review_count, view_count,
                    thumbnail_url, created_at, updated_at
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7,
                    $8, $9, $10, $11, $12,
                    $13, $14, $15, $16, $17,
                    $18, $19, $20, $21, $22,
                    $23, $24, $24
                )
                """,
                academy_id,
                acad["name"],
                acad["description"],
                acad["address"],
                acad["region_depth1"],
                acad["region_depth2"],
                acad["region_depth3"],
                acad["latitude"],
                acad["longitude"],
                acad["phone"],
                acad["operating_hours"],
                acad["target_ages"],
                acad["age_min"],
                acad["age_max"],
                acad["monthly_cost_min"],
                acad["monthly_cost_max"],
                acad["cost_info"],
                "manual",
                "active",
                acad["rating_avg"],
                acad["review_count"],
                acad["view_count"],
                PLACEHOLDER_IMAGES[i % len(PLACEHOLDER_IMAGES)],
                now,
            )

            # Insert academy-category relationships
            for slug in acad["category_slugs"]:
                cat_id = slug_to_id[slug]
                await conn.execute(
                    """
                    INSERT INTO academy_categories (academy_id, category_id, created_at)
                    VALUES ($1, $2, $3)
                    """,
                    academy_id,
                    cat_id,
                    now,
                )

            # Insert 1-2 sample images per academy
            for img_idx in range(2):
                await conn.execute(
                    """
                    INSERT INTO academy_images (id, academy_id, image_url, sort_order, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $5)
                    """,
                    uuid.uuid4(),
                    academy_id,
                    f"https://placehold.co/800x600/E8F5E9/2E7D32?text={acad['name'][:6]}+{img_idx + 1}",
                    img_idx,
                    now,
                )

        print(f"  Inserted {len(ACADEMIES)} academies with categories and images.")
        print("Seed complete!")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(seed())
