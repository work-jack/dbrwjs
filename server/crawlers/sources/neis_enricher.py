"""
NEIS 데이터 기반 기존 학원 정보 보강 크롤러.

기존 DB에 있는 학원 레코드에 교습비(비용)와 대상 연령 정보를 추가한다.
새로운 학원을 삽입하지 않고, 기존 레코드만 업데이트한다.

Source: https://open.neis.go.kr/hub/acaInsTiInfo
"""

from __future__ import annotations

import asyncio
import logging
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any

import asyncpg
import httpx

logger = logging.getLogger(__name__)

# ── API Configuration ───────────────────────────────────────────────
API_URL = "https://open.neis.go.kr/hub/acaInsTiInfo"
PAGE_SIZE = 1000
RATE_LIMIT_DELAY = 0.2  # 5 req/sec

# 시도교육청 코드 (짧은 이름 → 코드)
REGION_CODES: dict[str, str] = {
    "서울": "B10",
    "부산": "C10",
    "대구": "D10",
    "인천": "E10",
    "광주": "F10",
    "대전": "G10",
    "울산": "H10",
    "세종": "I10",
    "경기": "J10",
    "강원": "K10",
    "충북": "M10",
    "충남": "N10",
    "전북": "P10",
    "전남": "Q10",
    "경북": "R10",
    "경남": "S10",
    "제주": "T10",
}

# 짧은 지역명 → DB의 region_depth1에서 사용하는 긴 이름 매핑
REGION_LONG_NAMES: dict[str, list[str]] = {
    "서울": ["서울", "서울특별시"],
    "부산": ["부산", "부산광역시"],
    "대구": ["대구", "대구광역시"],
    "인천": ["인천", "인천광역시"],
    "광주": ["광주", "광주광역시"],
    "대전": ["대전", "대전광역시"],
    "울산": ["울산", "울산광역시"],
    "세종": ["세종", "세종특별자치시"],
    "경기": ["경기", "경기도"],
    "강원": ["강원", "강원특별자치도", "강원도"],
    "충북": ["충북", "충청북도"],
    "충남": ["충남", "충청남도"],
    "전북": ["전북", "전북특별자치도", "전라북도"],
    "전남": ["전남", "전라남도"],
    "경북": ["경북", "경상북도"],
    "경남": ["경남", "경상남도"],
    "제주": ["제주", "제주특별자치도"],
}

# 이름 정규화에서 제거할 접미사
_SUFFIX_RE = re.compile(r"(학원|교습소|센터|아카데미|스쿨|스튜디오|클래스)$")
_WHITESPACE_RE = re.compile(r"\s+")


@dataclass
class EnrichStats:
    """보강 작업 통계."""

    region: str = ""
    total_fetched: int = 0
    matched: int = 0
    updated: int = 0
    skipped_no_data: int = 0
    skipped_existing: int = 0
    errors: int = 0

    def summary(self) -> str:
        return (
            f"[{self.region}] fetched={self.total_fetched} "
            f"matched={self.matched} updated={self.updated} "
            f"skipped_no_data={self.skipped_no_data} "
            f"skipped_existing={self.skipped_existing} "
            f"errors={self.errors}"
        )


# ── Name normalization ──────────────────────────────────────────────

def normalize_name(name: str) -> str:
    """학원명을 정규화한다: 공백 제거, 접미사 제거, 소문자 변환."""
    # 유니코드 정규화 (NFC)
    name = unicodedata.normalize("NFC", name)
    # 공백 제거
    name = _WHITESPACE_RE.sub("", name)
    # 접미사 제거
    name = _SUFFIX_RE.sub("", name)
    # 소문자 변환 (영어 부분)
    name = name.lower()
    return name


# ── Cost parsing ────────────────────────────────────────────────────

def parse_tuition(psnby_thcc: str) -> tuple[int | None, int | None]:
    """
    교습비 문자열을 파싱하여 (min, max) 원 단위로 반환한다.

    Examples:
        "150000" → (150000, 150000)
        "월 15만원" → (150000, 150000)
        "100000~200000" → (100000, 200000)
        "월150,000원" → (150000, 150000)
        "" → (None, None)
    """
    if not psnby_thcc or not psnby_thcc.strip():
        return None, None

    text = psnby_thcc.strip()

    # "과목:금액, 과목:금액" 패턴 (PSNBY_THCC_CNTNT)
    # 예: "문법 영어:268000, 리딩:268000, 스피킹:192000"
    colon_pattern = re.compile(r":\s*([\d,]+)")
    colon_matches = colon_pattern.findall(text)
    if len(colon_matches) >= 2:
        values = [int(v.replace(",", "")) for v in colon_matches if int(v.replace(",", "")) > 0]
        if values:
            return min(values), max(values)
    elif len(colon_matches) == 1:
        value = int(colon_matches[0].replace(",", ""))
        if value > 0:
            return value, value

    # "만원" 패턴: "15만원", "월 15만원", "15만5천원" 등
    man_pattern = re.compile(r"(\d+)\s*만\s*(\d*)\s*(?:천\s*)?원?")
    man_match = man_pattern.search(text)
    if man_match:
        man = int(man_match.group(1)) * 10000
        cheon = int(man_match.group(2)) * 1000 if man_match.group(2) else 0
        value = man + cheon
        return value, value

    # 범위 패턴: "100000~200000" or "100,000~200,000"
    range_pattern = re.compile(r"([\d,]+)\s*[~\-]\s*([\d,]+)")
    range_match = range_pattern.search(text)
    if range_match:
        min_val = int(range_match.group(1).replace(",", ""))
        max_val = int(range_match.group(2).replace(",", ""))
        if min_val > 0 and max_val > 0:
            return min_val, max_val

    # 단일 숫자: "150000" or "150,000"
    num_pattern = re.compile(r"([\d,]+)")
    num_match = num_pattern.search(text)
    if num_match:
        value = int(num_match.group(1).replace(",", ""))
        if value > 0:
            return value, value

    return None, None


# ── Age parsing ─────────────────────────────────────────────────────

def parse_target_ages(*texts: str) -> tuple[str | None, int | None, int | None]:
    """
    교습과정명 및 과정목록에서 대상 연령 정보를 추출한다.
    여러 텍스트 필드를 결합하여 분석한다.

    Returns:
        (target_ages_text, age_min, age_max)

    Examples:
        "초등" → ("초등", 7, 12)
        "중등수학" → ("중등", 13, 15)
        "실용외국어(유아/초·중·고)" → ("유아/초등/중등/고등", 3, 18)
        "독서실(유아/초·중·고)" → ("유아/초등/중등/고등", 3, 18)
    """
    # 모든 텍스트를 결합
    combined = " ".join(t.strip() for t in texts if t and t.strip())
    if not combined:
        return None, None, None

    age_min: int | None = None
    age_max: int | None = None
    labels: list[str] = []

    def _add(label: str, lo: int, hi: int) -> None:
        nonlocal age_min, age_max
        if label not in labels:
            labels.append(label)
        age_min = lo if age_min is None else min(age_min, lo)
        age_max = hi if age_max is None else max(age_max, hi)

    # 순서 중요: 더 구체적인 패턴을 먼저 매칭
    if "영유아" in combined:
        _add("영유아", 0, 6)
    elif "유아" in combined or "유치" in combined:
        _add("유아", 3, 6)

    # "초등", "초·중", "초중", "초," (e.g. "(초,중등)") 패턴
    if re.search(r"초등|초·중|초중|초\s*학|초[,\s]", combined):
        _add("초등", 7, 12)

    # "중등", "초·중", "중·고", "중고", ",중" 패턴
    if re.search(r"중등|초·중|초중|중·고|중고|[,\s]중", combined):
        _add("중등", 13, 15)

    # "고등", "중·고", "중고", "고교", "·고" 패턴
    if re.search(r"고등|중·고|중고|고교|·고[)\s]", combined):
        _add("고등", 16, 18)

    # "성인", "일반인" 패턴 (단, "일반" 단독은 너무 넓어서 제외)
    if "성인" in combined or "일반인" in combined:
        _add("성인", 19, 99)

    if not labels:
        return None, None, None

    target_ages_text = "/".join(labels)
    return target_ages_text, age_min, age_max


# ── Matching logic ──────────────────────────────────────────────────

@dataclass
class AcademyIndex:
    """지역별 학원 인메모리 인덱스. 정규화된 이름 기반 빠른 검색."""

    # normalized_name → list of (id, name, address, phone)
    by_name: dict[str, list[tuple[str, str, str, str]]] = field(default_factory=dict)
    # normalized_phone → list of (id, name, address)
    by_phone: dict[str, list[tuple[str, str, str]]] = field(default_factory=dict)


async def build_academy_index(
    conn: asyncpg.Connection,
    region_long_names: list[str],
) -> AcademyIndex:
    """해당 지역의 학원 데이터를 인메모리 인덱스로 구축한다."""
    rows = await conn.fetch(
        """
        SELECT id, name, address, phone
        FROM academies
        WHERE (
            region_depth1 = ANY($1::text[])
            OR address LIKE ANY(
                SELECT '%' || unnest($1::text[]) || '%'
            )
        )
        AND status != 'deleted'
        """,
        region_long_names,
    )

    index = AcademyIndex()
    for row in rows:
        aid = str(row["id"])
        name = row["name"] or ""
        address = row["address"] or ""
        phone = row["phone"] or ""

        norm_name = normalize_name(name)
        if norm_name:
            if norm_name not in index.by_name:
                index.by_name[norm_name] = []
            index.by_name[norm_name].append((aid, name, address, phone))

        norm_phone = _normalize_phone(phone)
        if norm_phone and len(norm_phone) >= 8:
            if norm_phone not in index.by_phone:
                index.by_phone[norm_phone] = []
            index.by_phone[norm_phone].append((aid, name, address))

    logger.info("인덱스 구축 완료: 학원 %d건, 고유 이름 %d건", len(rows), len(index.by_name))
    return index


def find_matching_academy(
    index: AcademyIndex,
    neis_name: str,
    neis_address: str | None,
    neis_phone: str | None,
) -> str | None:
    """
    NEIS 레코드를 인메모리 인덱스로 기존 학원과 매칭한다.

    Returns:
        academy_id (UUID as str) if matched, None otherwise.
    """
    normalized_neis = normalize_name(neis_name)
    if not normalized_neis:
        return None

    # 1. 정확한 정규화 이름 매칭
    candidates = index.by_name.get(normalized_neis)
    if candidates:
        # 주소 유사도로 최적 후보 선택
        if neis_address and len(candidates) > 1:
            best_id = None
            best_sim = -1.0
            for aid, _name, addr, phone in candidates:
                sim = _address_similarity(neis_address, addr)
                if sim > best_sim:
                    best_sim = sim
                    best_id = aid
            if best_id and best_sim > 0.2:
                return best_id
        # 후보가 1개이면 바로 반환
        if len(candidates) == 1:
            return candidates[0][0]
        # 전화번호 매칭
        if neis_phone:
            norm_neis_phone = _normalize_phone(neis_phone)
            for aid, _name, _addr, phone in candidates:
                if _normalize_phone(phone) == norm_neis_phone:
                    return aid
        # 여러 후보 중 첫 번째 반환 (같은 이름이니 reasonable)
        return candidates[0][0]

    # 2. 전화번호 매칭
    if neis_phone:
        norm_phone = _normalize_phone(neis_phone)
        if norm_phone and len(norm_phone) >= 8:
            phone_candidates = index.by_phone.get(norm_phone)
            if phone_candidates:
                # 이름 부분 매칭 확인
                for aid, name, _addr in phone_candidates:
                    norm_db = normalize_name(name)
                    if (normalized_neis in norm_db or norm_db in normalized_neis):
                        return aid

    return None


def _normalize_phone(phone: str) -> str:
    """전화번호에서 숫자만 추출한다."""
    return re.sub(r"[^\d]", "", phone)


def _address_similarity(addr1: str, addr2: str) -> float:
    """두 주소의 유사도를 0.0~1.0으로 반환한다 (간단한 토큰 기반)."""
    tokens1 = set(addr1.replace(",", " ").split())
    tokens2 = set(addr2.replace(",", " ").split())
    if not tokens1 or not tokens2:
        return 0.0
    intersection = tokens1 & tokens2
    union = tokens1 | tokens2
    return len(intersection) / len(union)


# ── Update logic ────────────────────────────────────────────────────

async def update_academy(
    conn: asyncpg.Connection,
    academy_id: str,
    cost_min: int | None,
    cost_max: int | None,
    cost_info: str | None,
    target_ages: str | None,
    age_min: int | None,
    age_max: int | None,
) -> bool:
    """
    기존 학원 레코드에 비용/연령 정보를 업데이트한다.
    이미 값이 있는 필드는 덮어쓰지 않는다.

    Returns:
        True if any field was updated, False otherwise.
    """
    import uuid as uuid_mod

    academy_uuid = uuid_mod.UUID(academy_id)

    # 현재 값 확인
    row = await conn.fetchrow(
        """
        SELECT monthly_cost_min, monthly_cost_max, cost_info,
               target_ages, age_min, age_max
        FROM academies WHERE id = $1
        """,
        academy_uuid,
    )
    if row is None:
        return False

    updates: list[str] = []
    params: list[Any] = []
    param_idx = 2  # $1은 academy_id

    if cost_min is not None and row["monthly_cost_min"] is None:
        updates.append(f"monthly_cost_min = ${param_idx}")
        params.append(cost_min)
        param_idx += 1

    if cost_max is not None and row["monthly_cost_max"] is None:
        updates.append(f"monthly_cost_max = ${param_idx}")
        params.append(cost_max)
        param_idx += 1

    if cost_info is not None and row["cost_info"] is None:
        updates.append(f"cost_info = ${param_idx}")
        params.append(cost_info)
        param_idx += 1

    if target_ages is not None and row["target_ages"] is None:
        updates.append(f"target_ages = ${param_idx}")
        params.append(target_ages)
        param_idx += 1

    if age_min is not None and row["age_min"] is None:
        updates.append(f"age_min = ${param_idx}")
        params.append(age_min)
        param_idx += 1

    if age_max is not None and row["age_max"] is None:
        updates.append(f"age_max = ${param_idx}")
        params.append(age_max)
        param_idx += 1

    if not updates:
        return False

    # source_names에 neis 추가
    updates.append(f"updated_at = NOW()")

    sql = f"UPDATE academies SET {', '.join(updates)} WHERE id = $1"
    await conn.execute(sql, academy_uuid, *params)

    # source_names에 neis 추가
    existing_row = await conn.fetchrow(
        "SELECT source_names FROM academies WHERE id = $1", academy_uuid
    )
    existing_names = existing_row["source_names"] if existing_row and existing_row["source_names"] else ""
    name_set = {s for s in existing_names.split(",") if s}
    if "neis" not in name_set:
        name_set.add("neis")
        await conn.execute(
            "UPDATE academies SET source_names = $1 WHERE id = $2",
            ",".join(sorted(name_set)),
            academy_uuid,
        )

    return True


# ── Main enrichment logic ───────────────────────────────────────────

class NEISEnricher:
    """NEIS 데이터로 기존 학원 정보를 보강하는 크롤러."""

    def __init__(self, api_key: str, db_url: str) -> None:
        self.api_key = api_key
        self.db_url = db_url

    async def enrich_region(self, region: str) -> EnrichStats:
        """한 지역의 학원 정보를 보강한다."""
        code = REGION_CODES.get(region)
        if code is None:
            raise ValueError(f"알 수 없는 지역: {region}. 가능한 지역: {', '.join(REGION_CODES.keys())}")

        stats = EnrichStats(region=region)
        region_long = REGION_LONG_NAMES.get(region, [region])

        conn = await asyncpg.connect(self.db_url)
        try:
            # 인메모리 인덱스 구축 (지역별 1회)
            index = await build_academy_index(conn, region_long)

            async with httpx.AsyncClient(timeout=30.0) as client:
                page_index = 1
                while True:
                    rows = await self._fetch_page(client, code, page_index)
                    if rows is None:
                        break

                    for row in rows:
                        stats.total_fetched += 1
                        await self._process_row(conn, row, index, stats)

                    logger.info(
                        "[%s] page %d: %d건 처리 (누적 matched=%d, updated=%d)",
                        region, page_index, len(rows), stats.matched, stats.updated,
                    )

                    if len(rows) < PAGE_SIZE:
                        break

                    page_index += 1
                    await asyncio.sleep(RATE_LIMIT_DELAY)
        finally:
            await conn.close()

        logger.info("[%s] 완료: %s", region, stats.summary())
        return stats

    async def enrich_all(self) -> list[EnrichStats]:
        """모든 지역의 학원 정보를 보강한다."""
        all_stats: list[EnrichStats] = []
        for region in REGION_CODES:
            try:
                stats = await self.enrich_region(region)
                all_stats.append(stats)
            except Exception:
                logger.exception("[%s] 보강 중 오류 발생", region)
        return all_stats

    async def _fetch_page(
        self,
        client: httpx.AsyncClient,
        region_code: str,
        page_index: int,
    ) -> list[dict[str, Any]] | None:
        """NEIS API에서 한 페이지의 데이터를 가져온다."""
        params: dict[str, Any] = {
            "KEY": self.api_key,
            "Type": "json",
            "pIndex": page_index,
            "pSize": PAGE_SIZE,
            "ATPT_OFCDC_SC_CODE": region_code,
        }

        retry_count = 0
        max_retries = 3

        while retry_count <= max_retries:
            try:
                resp = await client.get(API_URL, params=params)
                resp.raise_for_status()
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if status == 429:
                    retry_count += 1
                    logger.warning("Rate limited — 5초 대기 후 재시도 (%d/%d)", retry_count, max_retries)
                    await asyncio.sleep(5)
                    continue
                if status >= 500:
                    retry_count += 1
                    logger.warning("서버 오류 %s — 3초 대기 후 재시도 (%d/%d)", status, retry_count, max_retries)
                    await asyncio.sleep(3)
                    continue
                logger.error("HTTP %s — 건너뜀", status)
                return None
            except httpx.RequestError as exc:
                logger.error("요청 오류: %s", exc)
                return None

            data = resp.json()
            return self._extract_rows(data)

        return None

    @staticmethod
    def _extract_rows(data: dict[str, Any]) -> list[dict[str, Any]] | None:
        """JSON 응답에서 row 목록을 추출한다."""
        aca_info = data.get("acaInsTiInfo")
        if not aca_info or not isinstance(aca_info, list):
            return None
        for item in aca_info:
            if "row" in item:
                return item["row"]
        return None

    async def _process_row(
        self,
        conn: asyncpg.Connection,
        row: dict[str, Any],
        index: AcademyIndex,
        stats: EnrichStats,
    ) -> None:
        """NEIS 레코드 1건을 처리하여 매칭 및 업데이트한다."""
        neis_name = (row.get("ACA_NM") or "").strip()
        if not neis_name:
            stats.skipped_no_data += 1
            return

        neis_address = (row.get("FA_RDNMA") or "").strip()
        neis_detail = (row.get("FA_RDNDA") or "").strip()
        if neis_detail:
            neis_address = f"{neis_address} {neis_detail}".strip()

        phone_raw = (row.get("THCC_OTCM") or "").strip()
        neis_phone = phone_raw if phone_raw and phone_raw != "." else None

        # 비용 파싱 — PSNBY_THCC_CNTNT 필드에 상세 교습비가 있음
        # 예: "문법 영어:268000, 리딩:268000, 수능독해:268000"
        cost_raw = (row.get("PSNBY_THCC_CNTNT") or row.get("PSNBY_THCC") or "").strip()
        cost_min, cost_max = parse_tuition(cost_raw)
        cost_info = cost_raw if cost_raw else None

        # 연령 파싱 (과정명 + 과정목록 모두 참조)
        crse_nm = (row.get("LE_CRSE_NM") or "").strip()
        crse_list = (row.get("LE_CRSE_LIST_NM") or "").strip()
        target_ages, age_min, age_max = parse_target_ages(crse_nm, crse_list)

        # 보강할 데이터가 없으면 건너뜀
        if cost_min is None and target_ages is None:
            stats.skipped_no_data += 1
            return

        # 매칭 시도 (인메모리 인덱스 사용)
        try:
            academy_id = find_matching_academy(
                index, neis_name, neis_address, neis_phone
            )
        except Exception:
            logger.exception("매칭 오류 (name=%s)", neis_name)
            stats.errors += 1
            return

        if academy_id is None:
            return

        stats.matched += 1

        # 업데이트
        try:
            updated = await update_academy(
                conn, academy_id, cost_min, cost_max, cost_info, target_ages, age_min, age_max
            )
            if updated:
                stats.updated += 1
            else:
                stats.skipped_existing += 1
        except Exception:
            logger.exception("업데이트 오류 (academy_id=%s)", academy_id)
            stats.errors += 1
