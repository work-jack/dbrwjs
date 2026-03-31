# 육전 API 명세 — 교육기관 (Academies)

> Base path: `/api/v1/academies`

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "ACADEMY_NOT_FOUND", "message": "교육기관을 찾을 수 없습니다." } }
```

---

## 1. 교육기관 검색

교육기관을 키워드, 카테고리, 연령, 위치 기반으로 검색한다.

- **Method:** `GET`
- **Path:** `/api/v1/academies`
- **Auth:** Public

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `q` | string | N | - | 검색 키워드 (학원명, 주소) |
| `category` | string | N | - | 카테고리 slug (예: `art`, `math`, `english`, `coding`, `science`, `music`, `language_dev`, `physical`, `arts_sports`, `korean`) |
| `age_min` | int | N | - | 최소 대상 연령 |
| `age_max` | int | N | - | 최대 대상 연령 |
| `lat` | float | N | - | 위도 (위치 기반 검색 시 필수) |
| `lng` | float | N | - | 경도 (위치 기반 검색 시 필수) |
| `radius` | int | N | 3000 | 검색 반경 (m, 최대 10000) |
| `sort` | string | N | `distance_asc` | 정렬: `distance_asc`, `rating_desc`, `cost_asc`, `review_count_desc` |
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 (최대 50) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "아이엠 미술학원",
        "categories": [
          {
            "slug": "art",
            "name": "미술"
          }
        ],
        "rating_avg": 4.5,
        "review_count": 23,
        "age_range": "5~10세",
        "monthly_cost": 150000,
        "cost_label": "주 2회 월 15만원",
        "address": "서울 강남구 역삼동 123-4",
        "lat": 37.4969,
        "lng": 127.0278,
        "distance_m": 450,
        "phone": "02-1234-5678",
        "thumbnail_url": "https://cdn.example.com/academy/1/thumb.jpg"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 58,
      "total_pages": 3
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 검색 성공 |
| 400 | 잘못된 파라미터 (유효하지 않은 sort, 범위 초과 등) |
| 422 | 파라미터 타입/형식 오류 |

---

## 2. 지도용 교육기관 좌표 목록

지도에 핀을 렌더링하기 위한 좌표 + 최소 정보만 반환한다. 페이지네이션 없이 반경 내 전체 반환 (최대 200개).

- **Method:** `GET`
- **Path:** `/api/v1/academies/map`
- **Auth:** Public

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `lat` | float | Y | - | 지도 중심 위도 |
| `lng` | float | Y | - | 지도 중심 경도 |
| `radius` | int | N | 3000 | 반경 (m) |
| `category` | string | N | - | 카테고리 slug 필터 |
| `age_min` | int | N | - | 최소 대상 연령 |
| `age_max` | int | N | - | 최대 대상 연령 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "아이엠 미술학원",
        "category_slugs": ["art", "arts_sports"],
        "rating_avg": 4.5,
        "lat": 37.4969,
        "lng": 127.0278
      }
    ],
    "count": 45
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 400 | lat/lng 누락 또는 유효하지 않은 값 |

---

## 3. 주변 인기 교육기관

홈 화면에서 사용하는 주변 인기 교육기관 목록. 평점 높은 순으로 정렬.

- **Method:** `GET`
- **Path:** `/api/v1/academies/popular`
- **Auth:** Public

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `lat` | float | Y | - | 현재 위치 위도 |
| `lng` | float | Y | - | 현재 위치 경도 |
| `limit` | int | N | 10 | 반환 개수 (최대 20) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "아이엠 미술학원",
        "categories": [
          {
            "slug": "art",
            "name": "미술"
          }
        ],
        "rating_avg": 4.5,
        "review_count": 23,
        "distance_m": 450,
        "thumbnail_url": "https://cdn.example.com/academy/1/thumb.jpg"
      }
    ]
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 400 | lat/lng 누락 |

---

## 4. 교육기관 상세

교육기관의 전체 정보를 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/academies/{academy_id}`
- **Auth:** Public

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "아이엠 미술학원",
    "categories": [
      {
        "slug": "art",
        "name": "미술"
      }
    ],
    "description": "창의적 미술 교육 전문 학원입니다.",
    "rating_avg": 4.5,
    "review_count": 23,
    "age_range": "5~10세",
    "address": "서울 강남구 역삼동 123-4",
    "lat": 37.4969,
    "lng": 127.0278,
    "phone": "02-1234-5678",
    "images": [
      "https://cdn.example.com/academy/1/img1.jpg",
      "https://cdn.example.com/academy/1/img2.jpg"
    ],
    "cost": {
      "monthly_cost": 150000,
      "sessions_per_week": 2,
      "label": "주 2회 월 15만원"
    },
    "operation": {
      "hours": "09:00~18:00",
      "target": "유아~초등 저학년",
      "capacity": 15
    },
    "recent_reviews": [
      {
        "id": "660e8400-e29b-41d4-a716-446655440101",
        "user_nickname": "행복맘",
        "rating": 5,
        "content": "아이가 정말 좋아해요!",
        "photos": [],
        "created_at": "2026-03-25T10:30:00Z"
      }
    ],
    "is_saved": false,
    "created_at": "2025-01-15T00:00:00Z"
  },
  "message": ""
}
```

> `is_saved`: 로그인 상태면 해당 사용자의 저장 여부 반환, 비로그인이면 항상 `false`.
> `recent_reviews`: 최근 리뷰 3개까지 포함.

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 404 | 해당 교육기관이 존재하지 않음 |

---

## 5. 카테고리 목록

전체 카테고리 목록을 반환한다. 홈 카테고리 칩, 검색 필터, 카테고리 탐색에서 사용.

- **Method:** `GET`
- **Path:** `/api/v1/categories`
- **Auth:** Public

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      { "slug": "arts_sports", "name": "예체능", "icon_url": "https://cdn.example.com/icons/arts_sports.svg" },
      { "slug": "korean", "name": "국어", "icon_url": "https://cdn.example.com/icons/korean.svg" },
      { "slug": "math", "name": "수학", "icon_url": "https://cdn.example.com/icons/math.svg" },
      { "slug": "english", "name": "영어", "icon_url": "https://cdn.example.com/icons/english.svg" },
      { "slug": "language_dev", "name": "언어발달", "icon_url": "https://cdn.example.com/icons/language_dev.svg" },
      { "slug": "coding", "name": "코딩", "icon_url": "https://cdn.example.com/icons/coding.svg" },
      { "slug": "science", "name": "과학", "icon_url": "https://cdn.example.com/icons/science.svg" },
      { "slug": "music", "name": "음악", "icon_url": "https://cdn.example.com/icons/music.svg" },
      { "slug": "art", "name": "미술", "icon_url": "https://cdn.example.com/icons/art.svg" },
      { "slug": "physical", "name": "체육", "icon_url": "https://cdn.example.com/icons/physical.svg" }
    ]
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |

---

## 6. 교육기관 저장/해제 (토글)

교육기관을 저장하거나 저장 해제한다.

- **Method:** `POST`
- **Path:** `/api/v1/academies/{academy_id}/save`
- **Auth:** User (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "is_saved": true
  },
  "message": "교육기관을 저장했습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 저장/해제 성공 |
| 401 | 인증 필요 |
| 404 | 교육기관이 존재하지 않음 |
