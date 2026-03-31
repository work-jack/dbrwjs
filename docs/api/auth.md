# 육전 API 명세 — 인증 (Auth)

> Base path: `/api/v1/auth`

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "AUTH_FAILED", "message": "인증에 실패했습니다." } }
```

---

## 인증 방식

- **OAuth 2.0**: 카카오, 네이버 소셜 로그인
- **JWT**: Access Token (헤더 `Authorization: Bearer <token>`)
- **토큰 수명**: Access Token 1시간, Refresh Token 14일
- **플로우**: 프론트에서 OAuth 인가 코드를 받아 백엔드에 전달 → 백엔드가 Provider에서 사용자 정보 조회 → JWT 발급

---

## 1. 카카오 로그인

카카오 OAuth 인가 코드로 로그인/회원가입을 처리한다. 신규 사용자는 자동 회원가입.

- **Method:** `POST`
- **Path:** `/api/v1/auth/kakao`
- **Auth:** Public

### Request Body (`application/json`)

```json
{
  "code": "카카오_인가_코드",
  "redirect_uri": "https://example.com/oauth/kakao/callback"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `code` | string | Y | 카카오 OAuth 인가 코드 |
| `redirect_uri` | string | Y | 프론트에서 사용한 redirect URI |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440001",
      "nickname": "행복맘",
      "provider": "kakao",
      "is_new": false
    }
  },
  "message": ""
}
```

> `is_new`: 최초 가입 시 `true`, 기존 사용자 로그인 시 `false`.

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 로그인 성공 (기존 사용자 또는 신규 가입) |
| 400 | 인가 코드 누락 또는 잘못된 형식 |
| 401 | 카카오 인증 실패 (유효하지 않은 코드) |
| 502 | 카카오 API 호출 실패 |

---

## 2. 네이버 로그인

네이버 OAuth 인가 코드로 로그인/회원가입을 처리한다.

- **Method:** `POST`
- **Path:** `/api/v1/auth/naver`
- **Auth:** Public

### Request Body (`application/json`)

```json
{
  "code": "네이버_인가_코드",
  "state": "csrf_state_값",
  "redirect_uri": "https://example.com/oauth/naver/callback"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `code` | string | Y | 네이버 OAuth 인가 코드 |
| `state` | string | Y | CSRF 방지 state 값 |
| `redirect_uri` | string | Y | 프론트에서 사용한 redirect URI |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440002",
      "nickname": "슬기맘",
      "provider": "naver",
      "is_new": true
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 로그인 성공 |
| 400 | 인가 코드 또는 state 누락 |
| 401 | 네이버 인증 실패 |
| 502 | 네이버 API 호출 실패 |

---

## 3. 토큰 갱신

만료된 Access Token을 Refresh Token으로 갱신한다.

- **Method:** `POST`
- **Path:** `/api/v1/auth/refresh`
- **Auth:** Public (Refresh Token 필요)

### Request Body (`application/json`)

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `refresh_token` | string | Y | 갱신 토큰 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 3600
  },
  "message": ""
}
```

> Refresh Token도 함께 갱신된다 (Rotation 방식).

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 갱신 성공 |
| 401 | Refresh Token 만료 또는 유효하지 않음 |

---

## 4. 로그아웃

현재 사용자의 Refresh Token을 무효화한다.

- **Method:** `POST`
- **Path:** `/api/v1/auth/logout`
- **Auth:** User (JWT)

### Request Body

없음 (Access Token 헤더로 사용자 식별)

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "로그아웃되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 로그아웃 성공 |
| 401 | 인증 필요 |

---

## 5. 회원 탈퇴

사용자 계정을 삭제한다. 작성한 리뷰는 user_id를 NULL로 설정하여 익명화한다 (CASCADE 삭제하지 않음).

- **Method:** `DELETE`
- **Path:** `/api/v1/auth/withdraw`
- **Auth:** User (JWT)

### Request Body

없음

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "회원 탈퇴가 완료되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 탈퇴 성공 |
| 401 | 인증 필요 |

---

## 6. 관리자 로그인

별도의 관리자 계정으로 로그인한다 (OAuth 아님, 이메일/비밀번호). `admin_users` 테이블을 참조하여 인증한다.

- **Method:** `POST`
- **Path:** `/api/v1/auth/admin/login`
- **Auth:** Public

### Request Body (`application/json`)

```json
{
  "email": "admin@yukjeon.kr",
  "password": "password123"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `email` | string | Y | 관리자 이메일 |
| `password` | string | Y | 비밀번호 |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440100",
      "email": "admin@yukjeon.kr",
      "role": "admin"
    }
  },
  "message": ""
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 로그인 성공 |
| 400 | 이메일 또는 비밀번호 누락 |
| 401 | 이메일 또는 비밀번호 불일치 |

---

## 7. 관리자 비밀번호 변경

현재 로그인한 관리자의 비밀번호를 변경한다.

- **Method:** `PATCH`
- **Path:** `/api/v1/auth/admin/password`
- **Auth:** Admin (JWT)

### Request Body (`application/json`)

```json
{
  "current_password": "old_password123",
  "new_password": "new_password456"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `current_password` | string | Y | 현재 비밀번호 |
| `new_password` | string | Y | 새 비밀번호 (8자 이상, 영문+숫자 포함) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": null,
  "message": "비밀번호가 변경되었습니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 변경 성공 |
| 400 | 새 비밀번호 형식 오류 |
| 401 | 인증 필요 또는 현재 비밀번호 불일치 |
| 403 | 관리자 권한 필요 |

---

## 공통 에러 코드

| Code | Description |
|------|-------------|
| `AUTH_TOKEN_EXPIRED` | Access Token 만료 |
| `AUTH_TOKEN_INVALID` | 유효하지 않은 토큰 |
| `AUTH_REFRESH_EXPIRED` | Refresh Token 만료 |
| `AUTH_FAILED` | OAuth 인증 실패 |
| `AUTH_PROVIDER_ERROR` | OAuth Provider 서버 오류 |

---

## JWT Payload 구조

```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440001",
  "role": "user",
  "provider": "kakao",
  "iat": 1711785600,
  "exp": 1711789200
}
```

| Field | Type | Description |
|-------|------|-------------|
| `sub` | string (UUID) | 사용자 ID |
| `role` | string | `user` 또는 `admin` |
| `provider` | string | `kakao`, `naver`, `email` (관리자) |
| `iat` | int | 발급 시간 (Unix timestamp) |
| `exp` | int | 만료 시간 (Unix timestamp) |
