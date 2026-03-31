# 육전 — PostgreSQL 데이터베이스 스키마

## 개요

- **DBMS**: PostgreSQL 15+ (AWS RDS)
- **ORM**: SQLAlchemy (FastAPI)
- **마이그레이션**: Alembic
- **네이밍**: snake_case 전체 적용
- **공통 컬럼**: 모든 테이블에 `created_at`, `updated_at` 포함
- **소프트 삭제**: 업체 삭제 요청 대응을 위해 `academies` 테이블에 soft delete 적용
- **확장**: PostGIS 또는 위경도 인덱스를 통한 위치 기반 검색

---

## 1. Extensions

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";    -- UUID 생성
CREATE EXTENSION IF NOT EXISTS "pg_trgm";      -- 텍스트 유사도 검색 (학원명 검색)
```

---

## 2. ENUM Types

```sql
-- OAuth 제공자
CREATE TYPE oauth_provider AS ENUM ('kakao', 'naver');

-- 사용자 역할
CREATE TYPE user_role AS ENUM ('user', 'admin');

-- 교육기관 데이터 출처
CREATE TYPE academy_source AS ENUM ('crawled', 'manual', 'business_request');

-- 교육기관 상태 (소프트 삭제 포함)
CREATE TYPE academy_status AS ENUM ('active', 'pending', 'hidden', 'deleted');

-- 리뷰 상태 (신고/관리자 처리)
CREATE TYPE review_status AS ENUM ('visible', 'reported', 'hidden', 'deleted');

-- 업체 요청 유형
CREATE TYPE business_request_type AS ENUM ('register', 'edit', 'delete');

-- 업체 요청 처리 상태
CREATE TYPE business_request_status AS ENUM ('pending', 'approved', 'rejected');

-- AI 추천 상태
CREATE TYPE recommendation_status AS ENUM ('pending', 'completed', 'failed');
```

---

## 3. 테이블 정의

### 3.1 `users` — 사용자

카카오/네이버 OAuth 로그인 사용자.

```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    oauth_provider  oauth_provider      NOT NULL,               -- 로그인 제공자
    oauth_id        VARCHAR(255)        NOT NULL,               -- 제공자측 고유 ID
    nickname        VARCHAR(100)        NOT NULL UNIQUE,        -- 표시 이름
    email           VARCHAR(255),                               -- 이메일 (선택, 제공자에 따라 없을 수 있음)
    profile_image   TEXT,                                       -- 프로필 이미지 URL
    role            user_role           NOT NULL DEFAULT 'user',
    is_active       BOOLEAN             NOT NULL DEFAULT TRUE,  -- 회원 탈퇴 시 FALSE
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_users_oauth UNIQUE (oauth_provider, oauth_id)
);

CREATE INDEX idx_users_email ON users (email) WHERE email IS NOT NULL;
CREATE INDEX idx_users_role ON users (role) WHERE role = 'admin';
```

---

### 3.2 `children` — 자녀 프로필

사용자당 복수 자녀 등록 가능. 검색 필터 기본값 및 AI 추천에 활용.

```sql
CREATE TABLE children (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID                NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    nickname        VARCHAR(50),                                -- 자녀 별칭 (예: "첫째")
    birth_year      SMALLINT            NOT NULL,               -- 출생 연도
    grade           VARCHAR(20),                                -- 학년 (예: "초등1", "7세")
    sort_order      SMALLINT            NOT NULL DEFAULT 0,     -- 표시 순서
    created_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_children_user_id ON children (user_id);
```

---

### 3.3 `categories` — 교육 카테고리

예체능, 국어, 수학, 영어, 언어발달, 코딩, 과학, 음악, 미술 등.

```sql
CREATE TABLE categories (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(50)         NOT NULL UNIQUE,        -- "수학", "예체능" 등
    slug            VARCHAR(50)         NOT NULL UNIQUE,        -- URL용: "math", "arts_sports"
    description     VARCHAR(200),
    icon_url        TEXT,                                       -- 카테고리 아이콘
    sort_order      SMALLINT            NOT NULL DEFAULT 0,     -- 홈 화면 표시 순서
    is_active       BOOLEAN             NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_categories_slug ON categories (slug);
```

---

### 3.4 `academies` — 교육기관

학원, 과외, 스터디 등. 소프트 삭제 지원.

```sql
CREATE TABLE academies (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(200)        NOT NULL,               -- 교육기관명
    description     TEXT,                                       -- 소개/설명

    -- 위치 정보
    address         VARCHAR(300)        NOT NULL,               -- 도로명 주소
    address_detail  VARCHAR(200),                               -- 상세 주소
    region_depth1   VARCHAR(50),                                -- 시/도 (예: "서울특별시")
    region_depth2   VARCHAR(50),                                -- 구/군 (예: "강남구")
    region_depth3   VARCHAR(50),                                -- 동/읍/면 (예: "역삼동")
    latitude        NUMERIC(10, 7)      NOT NULL,               -- 위도
    longitude       NUMERIC(10, 7)      NOT NULL,               -- 경도

    -- 연락처
    phone           VARCHAR(20),
    website         VARCHAR(500),

    -- 운영 정보
    operating_hours VARCHAR(200),                               -- "평일 09:00~18:00"
    target_ages     VARCHAR(100),                               -- "7세~13세", "초등전체"
    capacity        VARCHAR(100),                               -- "정원 15명"

    -- 연령 필터
    age_min         SMALLINT,                                   -- 대상 최소 연령
    age_max         SMALLINT,                                   -- 대상 최대 연령

    -- 비용 정보
    cost_info       TEXT,                                       -- 자유 형식 비용 설명
    monthly_cost_min INTEGER,                                   -- 월 최소 비용 (원) — 정렬/필터용
    monthly_cost_max INTEGER,                                   -- 월 최대 비용 (원)

    -- 이미지
    thumbnail_url   TEXT,                                       -- 대표 이미지

    -- 크롤링 메타데이터
    crawled_at      TIMESTAMPTZ,                                -- 크롤링 시점
    source_url      TEXT,                                       -- 크롤링 소스 URL
    source_hash     VARCHAR(64),                                -- 원본 데이터 해시 (변경 감지)

    -- 메타
    source          academy_source      NOT NULL DEFAULT 'manual',
    status          academy_status      NOT NULL DEFAULT 'active',
    rating_avg      NUMERIC(2, 1)       NOT NULL DEFAULT 0.0,   -- 캐시된 평균 평점
    review_count    INTEGER             NOT NULL DEFAULT 0,     -- 캐시된 리뷰 수
    view_count      INTEGER             NOT NULL DEFAULT 0,     -- 조회수

    deleted_at      TIMESTAMPTZ,                                -- 소프트 삭제 시각
    created_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ         NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_cost_min_max CHECK (
        monthly_cost_min IS NULL OR monthly_cost_max IS NULL
        OR monthly_cost_min <= monthly_cost_max
    )
);

-- 위치 기반 검색 (Bounding Box 쿼리)
CREATE INDEX idx_academies_location ON academies (latitude, longitude)
    WHERE status = 'active';

-- 지역 필터링
CREATE INDEX idx_academies_region ON academies (region_depth1, region_depth2, region_depth3)
    WHERE status = 'active';

-- 이름 검색 (trigram)
CREATE INDEX idx_academies_name_trgm ON academies USING gin (name gin_trgm_ops)
    WHERE status = 'active';

-- 상태 필터
CREATE INDEX idx_academies_status ON academies (status);

-- 정렬용 인덱스
CREATE INDEX idx_academies_rating ON academies (rating_avg DESC, review_count DESC)
    WHERE status = 'active';

CREATE INDEX idx_academies_cost ON academies (monthly_cost_min)
    WHERE status = 'active' AND monthly_cost_min IS NOT NULL;
```

---

### 3.5 `academy_categories` — 교육기관-카테고리 매핑 (N:M)

하나의 교육기관이 여러 카테고리에 속할 수 있음.

```sql
CREATE TABLE academy_categories (
    academy_id      UUID        NOT NULL REFERENCES academies(id) ON DELETE CASCADE,
    category_id     INTEGER     NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    PRIMARY KEY (academy_id, category_id)
);

CREATE INDEX idx_academy_categories_category ON academy_categories (category_id);
```

---

### 3.6 `academy_images` — 교육기관 이미지

상세 페이지 이미지 캐러셀용. 복수 이미지 지원.

```sql
CREATE TABLE academy_images (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    academy_id      UUID            NOT NULL REFERENCES academies(id) ON DELETE CASCADE,
    image_url       TEXT            NOT NULL,
    sort_order      SMALLINT        NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_academy_images_academy ON academy_images (academy_id, sort_order);
```

---

### 3.7 `reviews` — 리뷰

로그인 사용자만 작성 가능. 별점 1~5. 사용자 탈퇴 시 리뷰는 익명화 보존 (user_id → NULL).

```sql
CREATE TABLE reviews (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    academy_id      UUID            NOT NULL REFERENCES academies(id) ON DELETE CASCADE,
    user_id         UUID            REFERENCES users(id) ON DELETE SET NULL,  -- 탈퇴 시 NULL (익명화 보존)
    rating          SMALLINT        NOT NULL CHECK (rating BETWEEN 1 AND 5),  -- 별점
    content         TEXT            NOT NULL CHECK (char_length(content) >= 20 AND char_length(content) <= 1000), -- 20~1000자
    status          review_status   NOT NULL DEFAULT 'visible',
    report_count    INTEGER         NOT NULL DEFAULT 0,        -- 신고 횟수
    admin_note      TEXT,                                      -- 관리자 메모
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),

    -- 동일 사용자가 같은 학원에 리뷰 1개만
    CONSTRAINT uq_reviews_user_academy UNIQUE (user_id, academy_id)
);

CREATE INDEX idx_reviews_academy ON reviews (academy_id, created_at DESC)
    WHERE status = 'visible';

CREATE INDEX idx_reviews_user ON reviews (user_id, created_at DESC);

-- 관리자: 신고된 리뷰 조회
CREATE INDEX idx_reviews_reported ON reviews (report_count DESC)
    WHERE status = 'visible' AND report_count > 0;
```

---

### 3.8 `review_images` — 리뷰 첨부 이미지

```sql
CREATE TABLE review_images (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    review_id       UUID            NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    image_url       TEXT            NOT NULL,
    sort_order      SMALLINT        NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_review_images_review ON review_images (review_id);
```

---

### 3.9 `review_reports` — 리뷰 신고

중복 신고 방지.

```sql
CREATE TABLE review_reports (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    review_id       UUID            NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    user_id         UUID            NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reason          VARCHAR(500)    NOT NULL,                   -- 신고 사유
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_review_reports_user_review UNIQUE (user_id, review_id)
);

CREATE INDEX idx_review_reports_review ON review_reports (review_id);
```

---

### 3.10 `bookmarks` — 저장(찜)한 교육기관

```sql
CREATE TABLE bookmarks (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID            NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    academy_id      UUID            NOT NULL REFERENCES academies(id) ON DELETE CASCADE,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_bookmarks_user_academy UNIQUE (user_id, academy_id)
);

CREATE INDEX idx_bookmarks_user ON bookmarks (user_id, created_at DESC);
CREATE INDEX idx_bookmarks_academy ON bookmarks (academy_id);
```

---

### 3.11 `ai_recommendations` — AI 추천 이력

Claude API 호출 결과 저장. 사용자 행동 분석 및 추천 품질 개선용.

```sql
CREATE TABLE ai_recommendations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID            REFERENCES users(id) ON DELETE SET NULL,  -- 비로그인도 가능
    child_id        UUID            REFERENCES children(id) ON DELETE SET NULL,
    child_age       SMALLINT,                                   -- 입력된 아이 나이 (스냅샷)
    concern_text    TEXT,                                       -- 사용자 입력 고민 (저장 시 사용자 동의 필요, 동의 미시 NULL 저장)
    user_consented  BOOLEAN         NOT NULL DEFAULT FALSE,     -- 개인정보 저장 동의 여부
    response_text   TEXT,                                       -- Claude 전체 응답 (원문 보관)
    recommended_categories TEXT[],                              -- 추천된 카테고리 슬러그 배열
    status          recommendation_status NOT NULL DEFAULT 'pending',
    response_time_ms INTEGER,                                   -- API 응답 시간 (ms)
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ai_recommendations_user ON ai_recommendations (user_id, created_at DESC)
    WHERE user_id IS NOT NULL;
```

---

### 3.12 `business_requests` — 업체 등록/수정/삭제 요청

외부 업체가 자사 교육기관의 등록, 정보 수정, 삭제를 요청.

```sql
CREATE TABLE business_requests (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    academy_id      UUID            REFERENCES academies(id) ON DELETE SET NULL,  -- 수정/삭제 시
    request_type    business_request_type   NOT NULL,
    status          business_request_status NOT NULL DEFAULT 'pending',

    -- 요청자 정보
    requester_name  VARCHAR(100)    NOT NULL,                   -- 요청자명
    requester_phone VARCHAR(20)     NOT NULL,                   -- 연락처
    requester_email VARCHAR(255),                               -- 이메일
    business_number VARCHAR(20),                                -- 사업자등록번호

    -- 요청 내용
    request_data    JSONB           NOT NULL DEFAULT '{}',      -- 등록/수정할 데이터 (유연한 구조)
    request_reason  TEXT,                                       -- 삭제 사유 등

    -- 관리자 처리
    reviewed_by     UUID            REFERENCES users(id) ON DELETE SET NULL,
    reviewed_at     TIMESTAMPTZ,
    reject_reason   VARCHAR(500),                               -- 거부 사유
    admin_note      TEXT,                                       -- 관리자 메모

    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_business_requests_status ON business_requests (status, created_at DESC);
CREATE INDEX idx_business_requests_academy ON business_requests (academy_id)
    WHERE academy_id IS NOT NULL;
```

---

### 3.13 `refresh_tokens` — 리프레시 토큰

JWT 토큰 갱신 및 토큰 로테이션 감지용.

```sql
CREATE TABLE refresh_tokens (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID            NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash      VARCHAR(255)    NOT NULL,
    family_id       UUID            NOT NULL,                   -- for token rotation detection
    is_revoked      BOOLEAN         NOT NULL DEFAULT FALSE,
    expires_at      TIMESTAMPTZ     NOT NULL,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_family ON refresh_tokens(family_id);
CREATE INDEX idx_refresh_tokens_hash ON refresh_tokens(token_hash);
```

---

### 3.14 `admin_users` — 관리자

일반 사용자와 분리된 관리자 계정. 이메일/비밀번호 기반 인증.

```sql
CREATE TABLE admin_users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255)    NOT NULL UNIQUE,
    password_hash   VARCHAR(255)    NOT NULL,
    name            VARCHAR(50)     NOT NULL,
    is_active       BOOLEAN         NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);
```

---

## 4. 관계도 (ER 요약)

```
users ─────┬──< children
           ├──< reviews ──< review_images
           │       └──< review_reports
           ├──< bookmarks
           ├──< ai_recommendations
           └──< refresh_tokens

academies ─┬──< academy_categories >── categories
           ├──< academy_images
           ├──< reviews
           ├──< bookmarks
           └──< business_requests

admin_users (독립 테이블)
```

---

## 5. updated_at 자동 갱신 트리거

모든 테이블의 `updated_at`을 UPDATE 시 자동으로 현재 시각으로 갱신.

```sql
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 각 테이블에 트리거 적용
DO $$
DECLARE
    t TEXT;
BEGIN
    FOR t IN
        SELECT unnest(ARRAY[
            'users', 'children', 'categories', 'academies',
            'academy_images', 'reviews', 'ai_recommendations',
            'business_requests', 'admin_users'
        ])
    LOOP
        EXECUTE format(
            'CREATE TRIGGER set_updated_at BEFORE UPDATE ON %I
             FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at()',
            t
        );
    END LOOP;
END;
$$;
```

---

## 6. 리뷰 집계 캐시 트리거

`reviews` INSERT/UPDATE/DELETE 시 `academies.rating_avg`, `academies.review_count` 자동 갱신.

```sql
CREATE OR REPLACE FUNCTION update_academy_review_stats()
RETURNS TRIGGER AS $$
DECLARE
    target_academy_id UUID;
BEGIN
    -- DELETE 시 OLD, 그 외 NEW
    target_academy_id := COALESCE(NEW.academy_id, OLD.academy_id);

    UPDATE academies
    SET rating_avg = COALESCE(
            (SELECT ROUND(AVG(rating)::numeric, 1)
             FROM reviews
             WHERE academy_id = target_academy_id AND status = 'visible'),
            0.0
        ),
        review_count = (
            SELECT COUNT(*)
            FROM reviews
            WHERE academy_id = target_academy_id AND status = 'visible'
        )
    WHERE id = target_academy_id;

    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_review_stats
AFTER INSERT OR UPDATE OR DELETE ON reviews
FOR EACH ROW EXECUTE FUNCTION update_academy_review_stats();
```

---

## 7. 초기 카테고리 시드 데이터

```sql
INSERT INTO categories (name, slug, sort_order) VALUES
    ('예체능',    'arts_sports',    1),
    ('언어발달',  'language_dev',   2),
    ('국어',      'korean',         3),
    ('수학',      'math',           4),
    ('영어',      'english',        5),
    ('코딩',      'coding',         6),
    ('과학',      'science',        7),
    ('음악',      'music',          8),
    ('미술',      'art',            9),
    ('체육',      'physical',      10),
    ('기타',      'etc',           11);
```

---

## 8. 인덱스 전략 요약

| 테이블 | 인덱스 | 용도 |
|--------|--------|------|
| `academies` | `(latitude, longitude) WHERE active` | 지도 Bounding Box 검색 |
| `academies` | `name gin_trgm_ops WHERE active` | 학원명 부분 검색 / 자동완성 |
| `academies` | `(region_depth1, depth2, depth3) WHERE active` | 지역 필터링 |
| `academies` | `(rating_avg DESC, review_count DESC) WHERE active` | 평점순 정렬 |
| `academies` | `(monthly_cost_min) WHERE active` | 비용순 정렬 |
| `academy_categories` | `(category_id)` | 카테고리별 교육기관 조회 |
| `reviews` | `(academy_id, created_at DESC) WHERE visible` | 교육기관별 최신 리뷰 |
| `reviews` | `(report_count DESC) WHERE visible AND > 0` | 관리자 신고 리뷰 대시보드 |
| `bookmarks` | `(user_id, created_at DESC)` | 마이페이지 저장 목록 |
| `business_requests` | `(status, created_at DESC)` | 관리자 대기 요청 목록 |
| `refresh_tokens` | `(user_id)`, `(family_id)`, `(token_hash)` | 토큰 조회/갱신/로테이션 감지 |

---

## 9. 설계 결정 사항

| 항목 | 결정 | 근거 |
|------|------|------|
| PK 타입 | UUID (users, academies 등), SERIAL (categories) | 외부 노출 ID는 UUID, 내부 참조용은 SERIAL |
| 위치 저장 | NUMERIC(10,7) | PostGIS 없이도 Bounding Box 쿼리 가능, 향후 PostGIS 마이그레이션 용이 |
| 리뷰 1인 1개 | UNIQUE(user_id, academy_id) | 중복 리뷰 방지, 수정은 UPDATE로 처리 |
| 평점 캐시 | `rating_avg`, `review_count` in academies | 매 조회마다 집계 쿼리 방지, 트리거로 동기화 |
| 소프트 삭제 | `status` + `deleted_at` | 업체 삭제 요청 시 데이터 보존, 복구 가능 |
| 업체 요청 데이터 | JSONB `request_data` | 등록/수정 요청의 필드가 유동적, 스키마 유연성 확보 |
| 리뷰 길이 제한 | CHECK(char_length >= 20 AND <= 1000) | DB 레벨 검증 (API validation과 이중 방어) |
| ON DELETE 정책 | CASCADE (종속 데이터), SET NULL (참조 보존) | 사용자 탈퇴 시 리뷰 익명화 보존(SET NULL), 북마크/자녀 삭제(CASCADE) |
| 관리자 분리 | `admin_users` 별도 테이블 | 일반 사용자(OAuth)와 관리자(이메일/비밀번호)의 인증 방식 분리 |
| 비용 검증 | CHECK(monthly_cost_min <= monthly_cost_max) | 최소 비용이 최대 비용보다 클 수 없음 |
| AI 개인정보 | `concern_text` nullable + `user_consented` | 사용자 동의 없이 개인 고민 텍스트를 저장하지 않음 |
| 닉네임 유일성 | `users.nickname UNIQUE` | 사용자 간 닉네임 중복 방지 |

---

## 10. 향후 확장 고려

- **PostGIS**: 반경 검색이 필요해지면 `geography` 타입 + `ST_DWithin` 으로 마이그레이션
- **전문 검색**: `tsvector` 컬럼 추가로 교육기관 설명 전문 검색
- **알림**: `notifications` 테이블 추가 (리뷰 답글, 업체 요청 결과 등)
- **리뷰 답글**: `review_comments` 테이블 (업체 답변 기능)
- **방문 인증**: `visits` 테이블 (실제 방문 인증 리뷰 차별화)
