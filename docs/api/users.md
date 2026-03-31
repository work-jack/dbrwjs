# 육전 API 명세 — 사용자 (Users)

> Base path: `/api/v1/users`

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "USER_NOT_FOUND", "message": "사용자를 찾을 수 없습니다." } }
```

---

## 1. 내 프로필 조회

현재 로그인한 사용자의 프로필 정보를 반환한다. 마이페이지(U7) 상단에서 사용.

- **Method:** `GET`
- **Path:** `/api/v1/users/me`
- **Auth:** User (JWT)

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "nickname": "행복맘",
    "provider": "kakao",
    "review_count": 5,
    "saved_count": 12,
    "children": [
      {
        "id": "880e8400-e29b-41d4-a716-446655440001",
        "nickname": "첫째",
        "birth_year": 2019,
        "age": 7,
        "grade": "초등 1학년"
      }
    ],
    "created_at": "2025-06-01T00:00:00Z"
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |

---

## 2. 닉네임 수정

사용자 닉네임을 변경한다.

- **Method:** `PATCH`
- **Path:** `/api/v1/users/me`
- **Auth:** User (JWT)

### Request Body (`application/json`)

```json
{
  "nickname": "새닉네임"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `nickname` | string | Y | 새 닉네임 (2~20자) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "nickname": "새닉네임"
  },
  "message": "닉네임이 변경되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 수정 성공 |
| 400 | 닉네임 형식 오류 (길이 등) |
| 401 | 인증 필요 |
| 409 | 이미 사용 중인 닉네임 |

---

## 3. 자녀 프로필 목록 조회

현재 사용자의 자녀 프로필 목록을 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/users/me/children`
- **Auth:** User (JWT)

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "880e8400-e29b-41d4-a716-446655440001",
        "nickname": "첫째",
        "birth_year": 2019,
        "age": 7,
        "grade": "초등 1학년",
        "created_at": "2025-06-01T00:00:00Z"
      },
      {
        "id": "880e8400-e29b-41d4-a716-446655440002",
        "nickname": "둘째",
        "birth_year": 2021,
        "age": 5,
        "grade": null,
        "created_at": "2025-08-15T00:00:00Z"
      }
    ]
  },
  "message": ""
}
```

> `age`: 현재 연도 기준 자동 계산.
> `grade`: 학년이 설정된 경우만 반환, 미취학 아동은 `null`.

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 401 | 인증 필요 |

---

## 4. 자녀 프로필 추가

자녀 프로필을 추가한다. 복수 자녀 지원 (최대 5명).

- **Method:** `POST`
- **Path:** `/api/v1/users/me/children`
- **Auth:** User (JWT)

### Request Body (`application/json`)

```json
{
  "nickname": "셋째",
  "birth_year": 2020,
  "grade": "유치원"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `nickname` | string | N | 자녀 닉네임 (2~20자) |
| `birth_year` | int | Y | 출생 연도 (2010~현재) |
| `grade` | string | N | 학년 (자동 계산되지만 수동 지정 가능) |

### Response — `201 Created`

```json
{
  "success": true,
  "data": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "nickname": "셋째",
    "birth_year": 2020,
    "age": 6,
    "grade": "유치원",
    "created_at": "2026-03-30T14:00:00Z"
  },
  "message": "자녀 프로필이 추가되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 201 | 추가 성공 |
| 400 | 유효성 검증 실패 (출생 연도 범위 등) |
| 401 | 인증 필요 |
| 409 | 자녀 등록 수 초과 (최대 5명) |

---

## 5. 자녀 프로필 수정

특정 자녀 프로필을 수정한다.

- **Method:** `PUT`
- **Path:** `/api/v1/users/me/children/{child_id}`
- **Auth:** User (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `child_id` | string (UUID) | 자녀 프로필 ID |

### Request Body (`application/json`)

```json
{
  "nickname": "우리첫째",
  "birth_year": 2020,
  "grade": "초등 1학년"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `nickname` | string | N | 자녀 닉네임 (2~20자) |
| `birth_year` | int | Y | 출생 연도 |
| `grade` | string | N | 학년 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "nickname": "우리첫째",
    "birth_year": 2020,
    "age": 6,
    "grade": "초등 1학년",
    "updated_at": "2026-03-30T15:00:00Z"
  },
  "message": "자녀 프로필이 수정되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 수정 성공 |
| 400 | 유효성 검증 실패 |
| 401 | 인증 필요 |
| 404 | 해당 자녀 프로필이 존재하지 않음 |

---

## 6. 자녀 프로필 삭제

특정 자녀 프로필을 삭제한다.

- **Method:** `DELETE`
- **Path:** `/api/v1/users/me/children/{child_id}`
- **Auth:** User (JWT)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `child_id` | string (UUID) | 자녀 프로필 ID |

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "자녀 프로필이 삭제되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 삭제 성공 |
| 401 | 인증 필요 |
| 404 | 해당 자녀 프로필이 존재하지 않음 |

---

## 7. 내가 쓴 리뷰 목록

현재 사용자가 작성한 리뷰 목록을 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/users/me/reviews`
- **Auth:** User (JWT)

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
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
          "name": "아이엠 미술학원",
          "category_slugs": ["art"]
        },
        "rating": 5,
        "content": "아이가 정말 좋아해요!",
        "photos": [],
        "created_at": "2026-03-25T10:30:00Z"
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

---

## 8. 저장한 교육기관 목록

현재 사용자가 저장한 교육기관 목록을 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/users/me/saved-academies`
- **Auth:** User (JWT)

### Request (Query Params)

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `page` | int | N | 1 | 페이지 번호 |
| `size` | int | N | 20 | 페이지당 항목 수 |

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
        "address": "서울 강남구 역삼동 123-4",
        "thumbnail_url": "https://cdn.example.com/academy/1/thumb.jpg",
        "saved_at": "2026-03-20T09:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "size": 20,
      "total_count": 12,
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
