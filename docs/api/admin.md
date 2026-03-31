# 육전 API 명세 — 관리자 (Admin)

> Base path: `/api/v1/admin`
>
> 모든 엔드포인트는 Admin 권한의 JWT가 필요하다.

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "FORBIDDEN", "message": "관리자 권한이 필요합니다." } }
```

---

## 대시보드

### 1. 대시보드 통계 조회

관리자 대시보드에 표시할 전체 통계를 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/admin/dashboard`
- **Auth:** Admin (JWT)

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "total_academies": 1250,
    "total_reviews": 3420,
    "total_users": 890,
    "pending_requests": 5,
    "reported_reviews": 3,
    "recent_stats": {
      "new_academies_7d": 12,
      "new_reviews_7d": 45,
      "new_users_7d": 23
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |

---

## 교육기관 관리

### 2. 교육기관 목록 조회 (관리자용)

관리자용 교육기관 전체 목록. 비공개 교육기관도 포함하며 일괄 관리를 위한 상세 필터를 제공한다.

- **Method:** `GET`
- **Path:** `/api/v1/admin/academies`
- **Auth:** Admin (JWT)

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `q` | string | N | - | 검색 (학원명, 주소, 전화번호) |
| `category` | string | N | - | 카테고리 slug |
| `status` | string | N | - | 상태: `active`, `hidden`, `pending` |
| `sort` | string | N | `created_desc` | 정렬: `created_desc`, `created_asc`, `name_asc`, `review_count_desc` |
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 (최대 100) |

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
        "status": "active",
        "address": "서울 강남구 역삼동 123-4",
        "phone": "02-1234-5678",
        "rating_avg": 4.5,
        "review_count": 23,
        "source": "crawled",
        "created_at": "2025-01-15T00:00:00Z",
        "updated_at": "2026-03-20T00:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 1250,
      "total_pages": 63
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |

---

### 3. 교육기관 등록

새 교육기관을 등록한다.

- **Method:** `POST`
- **Path:** `/api/v1/admin/academies`
- **Auth:** Admin (JWT)

### Request Body (`application/json`)

```json
{
  "name": "새로운 미술학원",
  "category_slugs": ["art", "arts_sports"],
  "description": "창의적 미술 교육 전문",
  "address": "서울 강남구 역삼동 456-7",
  "lat": 37.4980,
  "lng": 127.0300,
  "phone": "02-9876-5432",
  "age_range": "5~12세",
  "monthly_cost": 180000,
  "sessions_per_week": 3,
  "operation_hours": "10:00~19:00",
  "target": "유아~초등",
  "capacity": 20,
  "images": ["https://cdn.example.com/upload/temp1.jpg"],
  "status": "active"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Y | 학원명 |
| `category_slugs` | string[] | Y | 카테고리 slug 목록 |
| `description` | string | N | 설명 |
| `address` | string | Y | 주소 |
| `lat` | float | Y | 위도 |
| `lng` | float | Y | 경도 |
| `phone` | string | Y | 전화번호 |
| `age_range` | string | N | 대상 연령 |
| `monthly_cost` | int | N | 월 비용 (원) |
| `sessions_per_week` | int | N | 주당 수업 횟수 |
| `operation_hours` | string | N | 운영시간 |
| `target` | string | N | 대상 |
| `capacity` | int | N | 정원 |
| `images` | string[] | N | 이미지 URL 목록 |
| `status` | string | N | `active` (기본값), `hidden`, `pending` |

### Response — `201 Created`

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655441251",
    "name": "새로운 미술학원",
    "status": "active",
    "created_at": "2026-03-30T14:00:00Z"
  },
  "message": "교육기관이 등록되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 201 | 등록 성공 |
| 400 | 유효성 검증 실패 (필수 필드 누락, 형식 오류 등) |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 409 | 중복 교육기관 (이름+주소 동일) |

---

### 4. 교육기관 수정

기존 교육기관 정보를 수정한다.

- **Method:** `PUT`
- **Path:** `/api/v1/admin/academies/{academy_id}`
- **Auth:** Admin (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Request Body (`application/json`)

등록과 동일한 구조. 변경할 필드만 포함해도 된다 (partial update).

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "아이엠 미술학원",
    "status": "active",
    "updated_at": "2026-03-30T15:00:00Z"
  },
  "message": "교육기관 정보가 수정되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 수정 성공 |
| 400 | 유효성 검증 실패 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 404 | 교육기관이 존재하지 않음 |

---

### 5. 교육기관 삭제

교육기관을 삭제한다. 연관된 리뷰는 soft-delete 처리된다.

- **Method:** `DELETE`
- **Path:** `/api/v1/admin/academies/{academy_id}`
- **Auth:** Admin (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "교육기관이 삭제되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 삭제 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 404 | 교육기관이 존재하지 않음 |

---

## 업체 요청 관리

### 6. 업체 요청 목록 조회

업체에서 들어온 등록/수정/삭제 요청 목록을 조회한다.

- **Method:** `GET`
- **Path:** `/api/v1/admin/requests`
- **Auth:** Admin (JWT)

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `type` | string | N | - | 요청 유형: `register`, `update`, `delete` |
| `status` | string | N | `pending` | 상태: `pending`, `approved`, `rejected` |
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "aa0e8400-e29b-41d4-a716-446655440001",
        "type": "register",
        "status": "pending",
        "academy_name": "새 미술학원",
        "requester_name": "김사장",
        "requester_phone": "010-1234-5678",
        "requester_email": "kim@example.com",
        "admin_note": null,
        "details": {
          "name": "새 미술학원",
          "address": "서울 서초구 반포동 100",
          "phone": "02-1111-2222",
          "category": "art",
          "description": "등록 요청합니다."
        },
        "created_at": "2026-03-28T10:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 5,
      "total_pages": 1
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |

---

### 7. 업체 요청 상세 조회

특정 업체 요청의 상세 정보를 조회한다.

- **Method:** `GET`
- **Path:** `/api/v1/admin/requests/{request_id}`
- **Auth:** Admin (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `request_id` | string (UUID) | 요청 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "aa0e8400-e29b-41d4-a716-446655440001",
    "type": "update",
    "status": "pending",
    "academy_id": "550e8400-e29b-41d4-a716-446655440050",
    "academy_name": "기존 학원명",
    "requester_name": "김사장",
    "requester_phone": "010-1234-5678",
    "requester_email": "kim@example.com",
    "admin_note": null,
    "details": {
      "phone": "02-3333-4444",
      "monthly_cost": 200000,
      "description": "전화번호와 비용 정보 변경 요청드립니다."
    },
    "created_at": "2026-03-28T10:00:00Z"
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 404 | 요청이 존재하지 않음 |

---

### 8. 업체 요청 처리 (승인/거부)

업체 요청을 승인하거나 거부한다. 승인 시 해당 교육기관 데이터에 자동 반영된다.

- **Method:** `PATCH`
- **Path:** `/api/v1/admin/requests/{request_id}`
- **Auth:** Admin (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `request_id` | string (UUID) | 요청 ID |

### Request Body (`application/json`)

```json
{
  "status": "approved",
  "admin_note": "확인 후 승인 처리합니다."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | Y | `approved` 또는 `rejected` |
| `admin_note` | string | N | 관리자 메모 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "aa0e8400-e29b-41d4-a716-446655440001",
    "status": "approved",
    "admin_note": "확인 후 승인 처리합니다.",
    "processed_at": "2026-03-30T16:00:00Z"
  },
  "message": "요청이 승인되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 처리 성공 |
| 400 | 잘못된 status 값 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 404 | 요청이 존재하지 않음 |
| 409 | 이미 처리된 요청 |

---

## 리뷰 관리

### 9. 신고된 리뷰 목록 조회

신고 접수된 리뷰 목록을 조회한다.

- **Method:** `GET`
- **Path:** `/api/v1/admin/reviews`
- **Auth:** Admin (JWT)

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `status` | string | N | `reported` | 상태: `reported`, `hidden`, `deleted`, `cleared` |
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "660e8400-e29b-41d4-a716-446655440101",
        "academy": {
          "id": "550e8400-e29b-41d4-a716-446655440000",
          "name": "아이엠 미술학원"
        },
        "user": {
          "id": "770e8400-e29b-41d4-a716-446655440010",
          "nickname": "행복맘"
        },
        "rating": 1,
        "content": "신고된 리뷰 내용...",
        "status": "reported",
        "report_count": 3,
        "reports": [
          {
            "reporter_nickname": "다른사용자",
            "reason": "광고성 리뷰입니다.",
            "created_at": "2026-03-29T08:00:00Z"
          }
        ],
        "created_at": "2026-03-25T10:30:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 3,
      "total_pages": 1
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |

---

### 10. 리뷰 상태 변경 (숨김/삭제/해제)

신고된 리뷰를 숨김 처리, 삭제, 또는 신고 해제한다.

- **Method:** `PATCH`
- **Path:** `/api/v1/admin/reviews/{review_id}`
- **Auth:** Admin (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `review_id` | string (UUID) | 리뷰 ID |

### Request Body (`application/json`)

```json
{
  "status": "hidden",
  "admin_note": "광고성 리뷰로 판단되어 숨김 처리합니다."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `status` | string | Y | `hidden`, `deleted`, `cleared` (신고 해제) |
| `admin_note` | string | N | 관리자 처리 메모 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440101",
    "status": "hidden",
    "admin_note": "광고성 리뷰로 판단되어 숨김 처리합니다.",
    "processed_at": "2026-03-30T16:30:00Z"
  },
  "message": "리뷰가 숨김 처리되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 처리 성공 |
| 400 | 잘못된 status 값 |
| 401 | 인증 필요 |
| 403 | 관리자 권한 필요 |
| 404 | 리뷰가 존재하지 않음 |
