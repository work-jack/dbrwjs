# 육전 API 명세 — 업체 요청 (Business Requests)

> Base path: `/api/v1/business-requests`
>
> 업체(교육기관 운영자)가 교육기관 등록/수정/삭제 요청을 제출하고 처리 상태를 확인하는 공개 API.

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "REQUEST_NOT_FOUND", "message": "요청을 찾을 수 없습니다." } }
```

---

## 1. 업체 요청 제출

업체가 교육기관 등록/수정/삭제 요청을 제출한다. 관리자가 검토 후 처리한다.

- **Method:** `POST`
- **Path:** `/api/v1/business-requests`
- **Auth:** Public (인증 불필요)

### Request Body (`application/json`)

```json
{
  "type": "register",
  "academy_name": "새로운 미술학원",
  "request_data": {
    "address": "서울 강남구 역삼동 456-7",
    "phone": "02-9876-5432",
    "category": "art",
    "description": "창의적 미술 교육 전문 학원입니다.",
    "age_range": "5~12세",
    "monthly_cost": 180000
  },
  "contact_email": "owner@academy.com",
  "contact_phone": "010-1234-5678"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Y | 요청 유형: `register` (등록), `edit` (수정), `delete` (삭제) |
| `academy_name` | string | Y | 교육기관명 |
| `request_data` | object | Y | 요청 상세 데이터 (유형에 따라 자유 형식) |
| `contact_email` | string | Y | 연락 이메일 |
| `contact_phone` | string | Y | 연락 전화번호 |

#### `request_data` 참고 (유형별 예시)

**등록 (register):**
- `address`, `phone`, `category`, `description`, `age_range`, `monthly_cost` 등 교육기관 정보

**수정 (edit):**
- `academy_id` (기존 교육기관 UUID), 변경할 필드들

**삭제 (delete):**
- `academy_id` (삭제 요청 대상 교육기관 UUID), `reason` (삭제 사유)

### Response — `201 Created`

```json
{
  "success": true,
  "data": {
    "request_id": "aa0e8400-e29b-41d4-a716-446655440010",
    "status": "pending"
  },
  "message": "요청이 접수되었습니다. 관리자 검토 후 처리됩니다."
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 201 | 요청 접수 성공 |
| 400 | 유효성 검증 실패 (필수 필드 누락, 유효하지 않은 type 등) |
| 429 | 요청 빈도 초과 (IP당 시간 5회) |

---

## 2. 업체 요청 상태 조회

업체가 본인이 제출한 요청의 처리 상태를 확인한다.

- **Method:** `GET`
- **Path:** `/api/v1/business-requests/{request_id}/status`
- **Auth:** Public (인증 불필요)

### Path Params

| Param | Type | Description |
|-------|------|-------------|
| `request_id` | string (UUID) | 요청 ID (제출 시 발급받은 ID) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "request_id": "aa0e8400-e29b-41d4-a716-446655440010",
    "status": "pending",
    "admin_note": null
  },
  "message": ""
}
```

#### 처리 완료 시 응답 예시

```json
{
  "success": true,
  "data": {
    "request_id": "aa0e8400-e29b-41d4-a716-446655440010",
    "status": "approved",
    "admin_note": "확인 후 등록 처리되었습니다."
  },
  "message": ""
}
```

### `status` 값

| Status | Description |
|--------|-------------|
| `pending` | 검토 대기 중 |
| `approved` | 승인 완료 |
| `rejected` | 거부됨 |

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 조회 성공 |
| 404 | 해당 요청이 존재하지 않음 |
