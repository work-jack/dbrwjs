# 육전 API 명세 — 리뷰 (Reviews)

> Base path: `/api/v1`

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "REVIEW_NOT_FOUND", "message": "리뷰를 찾을 수 없습니다." } }
```

---

## 1. 교육기관 리뷰 목록

특정 교육기관의 전체 리뷰를 페이지네이션하여 반환한다. U10(전체 리뷰) 페이지에서 사용.

- **Method:** `GET`
- **Path:** `/api/v1/academies/{academy_id}/reviews`
- **Auth:** Public

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `sort` | string | N | `latest` | 정렬: `latest`, `rating_desc`, `rating_asc` |
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 (최대 50) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "academy": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "아이엠 미술학원",
      "rating_avg": 4.5,
      "review_count": 23
    },
    "items": [
      {
        "id": "660e8400-e29b-41d4-a716-446655440101",
        "user": {
          "id": "770e8400-e29b-41d4-a716-446655440010",
          "nickname": "행복맘"
        },
        "rating": 5,
        "content": "아이가 정말 좋아해요! 선생님이 친절하십니다.",
        "photos": [
          "https://cdn.example.com/reviews/101/photo1.jpg"
        ],
        "created_at": "2026-03-25T10:30:00Z",
        "updated_at": "2026-03-25T10:30:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 23,
      "total_pages": 2
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 404 | 교육기관이 존재하지 않음 |

---

## 2. 최근 리뷰 목록

홈 화면에서 사용하는 전체 최근 리뷰 목록 (교육기관 무관).

- **Method:** `GET`
- **Path:** `/api/v1/reviews/recent`
- **Auth:** Public

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `limit` | int | N | 3 | 반환 개수 (최대 10) |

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
          "name": "아이엠 미술학원",
          "category_slugs": ["art"]
        },
        "user": {
          "id": "770e8400-e29b-41d4-a716-446655440010",
          "nickname": "행복맘"
        },
        "rating": 5,
        "content": "아이가 정말 좋아해요!",
        "photos": [],
        "created_at": "2026-03-25T10:30:00Z"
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

---

## 3. 리뷰 작성

교육기관에 리뷰를 작성한다. 사진은 선택이며 `multipart/form-data`로 전송한다.

- **Method:** `POST`
- **Path:** `/api/v1/academies/{academy_id}/reviews`
- **Auth:** User (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `academy_id` | string (UUID) | 교육기관 ID |

### Request Body (`multipart/form-data`)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `rating` | int | Y | 별점 (1~5) |
| `content` | string | Y | 리뷰 내용 (20자 이상, 1000자 이하) |
| `photos` | File[] | N | 사진 파일 (최대 3장, 각 5MB 이하, jpg/png/webp) |

### Response — `201 Created`

```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440102",
    "academy_id": "550e8400-e29b-41d4-a716-446655440000",
    "rating": 5,
    "content": "아이가 정말 좋아해요! 선생님이 친절하십니다.",
    "photos": [
      "https://cdn.example.com/reviews/102/photo1.jpg"
    ],
    "created_at": "2026-03-30T14:00:00Z"
  },
  "message": "리뷰가 등록되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 201 | 리뷰 등록 성공 |
| 400 | 유효성 검증 실패 (별점 범위, 내용 길이 등) |
| 401 | 인증 필요 |
| 404 | 교육기관이 존재하지 않음 |
| 409 | 이미 리뷰를 작성함 (교육기관당 1개 제한) |

---

## 4. 리뷰 수정

자신이 작성한 리뷰를 수정한다.

- **Method:** `PUT`
- **Path:** `/api/v1/reviews/{review_id}`
- **Auth:** User (JWT, 본인만)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `review_id` | string (UUID) | 리뷰 ID |

### Request Body (`multipart/form-data`)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `rating` | int | Y | 별점 (1~5) |
| `content` | string | Y | 리뷰 내용 (20자 이상, 1000자 이하) |
| `photos` | File[] | N | 새로운 사진 파일 (기존 사진 교체) |
| `keep_photo_urls` | string[] | N | 유지할 기존 사진 URL 목록. multipart에서는 동일 필드명으로 여러 값을 전송 (예: `keep_photo_urls=url1&keep_photo_urls=url2`) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440102",
    "academy_id": "550e8400-e29b-41d4-a716-446655440000",
    "rating": 4,
    "content": "수정된 리뷰 내용입니다.",
    "photos": [
      "https://cdn.example.com/reviews/102/photo1.jpg"
    ],
    "updated_at": "2026-03-30T15:00:00Z"
  },
  "message": "리뷰가 수정되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 수정 성공 |
| 400 | 유효성 검증 실패 |
| 401 | 인증 필요 |
| 403 | 본인의 리뷰가 아님 |
| 404 | 리뷰가 존재하지 않음 |

---

## 5. 리뷰 삭제

자신이 작성한 리뷰를 삭제한다.

- **Method:** `DELETE`
- **Path:** `/api/v1/reviews/{review_id}`
- **Auth:** User (JWT, 본인만)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `review_id` | string (UUID) | 리뷰 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "리뷰가 삭제되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 삭제 성공 |
| 401 | 인증 필요 |
| 403 | 본인의 리뷰가 아님 |
| 404 | 리뷰가 존재하지 않음 |

---

## 6. 리뷰 신고

부적절한 리뷰를 신고한다.

- **Method:** `POST`
- **Path:** `/api/v1/reviews/{review_id}/report`
- **Auth:** User (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `review_id` | string (UUID) | 리뷰 ID |

### Request Body (`application/json`)

```json
{
  "reason": "광고성 리뷰입니다."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `reason` | string | Y | 신고 사유 (10자 이상, 500자 이하) |

### Response — `201 Created`

```json
{
  "success": true,
  "data": null,
  "message": "신고가 접수되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 201 | 신고 접수 성공 |
| 400 | 사유 누락 또는 길이 부족 |
| 401 | 인증 필요 |
| 404 | 리뷰가 존재하지 않음 |
| 409 | 이미 신고한 리뷰 |
