# 육전 API 명세 — AI 추천 (AI)

> Base path: `/api/v1/ai`
>
> AI팀이 구현하며, 백엔드 API 규격을 동일하게 따른다 (team.md 규칙).

---

## 공통 응답 형식

```json
// 성공
{ "success": true, "data": ..., "message": "" }

// 에러
{ "success": false, "error": { "code": "AI_SERVICE_ERROR", "message": "추천 서비스에 일시적 오류가 발생했습니다." } }
```

---

## 1. AI 맞춤 추천

아이의 나이와 고민 내용을 바탕으로 적합한 교육 카테고리와 발달 조언을 추천한다. Claude API를 사용하여 응답을 생성한다.

- **Method:** `POST`
- **Path:** `/api/v1/ai/recommend`
- **Auth:** Public

### Request Body (`application/json`)

```json
{
  "child_age": 7,
  "concern": "아이가 산만하고 집중을 잘 못해요",
  "consent": true
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `child_age` | int | Y | 아이 나이 (1~19) |
| `concern` | string | Y | 고민 내용 (10자 이상, 500자 이하) |
| `consent` | boolean | N | 품질 개선 목적 데이터 저장 동의 여부 (기본값: `false`) |

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "recommendations": [
      {
        "category_slug": "art",
        "category_name": "미술",
        "reason": "미술 활동은 집중력과 소근육 발달에 도움이 됩니다. 자유로운 창작 과정에서 자연스럽게 몰입하는 경험을 할 수 있습니다."
      },
      {
        "category_slug": "physical",
        "category_name": "체육",
        "reason": "체육 활동은 에너지를 건강하게 발산하고 규칙을 따르는 연습을 통해 자기 조절 능력을 키울 수 있습니다."
      }
    ],
    "advice": "7세 아이의 산만함은 발달 과정에서 자연스러운 현상일 수 있습니다. 짧은 시간 동안 집중하는 연습을 반복하면서 점차 집중 시간을 늘려가는 것이 효과적입니다. 흥미 있는 활동부터 시작하는 것을 권합니다.",
    "disclaimer": "AI 추천은 참고용이며 전문가 상담을 권장합니다."
  },
  "message": ""
}
```

### Response 필드 설명

| Field | Type | Description |
|-------|------|-------------|
| `recommendations` | array | 추천 카테고리 목록 (1~3개) |
| `recommendations[].category_slug` | string | 카테고리 slug (검색 연동용). 사용 가능한 값: `art`, `korean`, `math`, `english`, `language_dev`, `coding`, `science`, `music`, `physical`, `arts_sports` |
| `recommendations[].category_name` | string | 카테고리 한국어 이름 |
| `recommendations[].reason` | string | 해당 카테고리를 추천하는 이유 |
| `advice` | string | 아이 발달 관련 종합 조언 |
| `disclaimer` | string | 면책 고지 문구 (항상 고정) |

### Status Codes

| Code | Description |
|------|-------------|
| 200 | 추천 성공 |
| 400 | 유효성 검증 실패 (나이 범위, 고민 내용 길이 등) |
| 429 | 요청 빈도 초과 (Rate Limit: 분당 10회) |
| 503 | AI 서비스 일시 장애 (Claude API 오류) |

> **향후 고려사항:** 응답 시간 개선을 위해 SSE (Server-Sent Events) 스트리밍 방식 도입을 검토 중. 스트리밍 적용 시 `Accept: text/event-stream` 헤더를 통해 선택적으로 사용할 수 있도록 구현 예정.

---

## 2. 추천 질문 목록

AI 추천 페이지에서 사용하는 예시 고민 칩 목록을 반환한다.

- **Method:** `GET`
- **Path:** `/api/v1/ai/suggested-concerns`
- **Auth:** Public

### Response — `200 OK`

```json
{
  "success": true,
  "data": {
    "items": [
      { "id": "990e8400-e29b-41d4-a716-446655440001", "text": "또래보다 말이 느려요" },
      { "id": "990e8400-e29b-41d4-a716-446655440002", "text": "수학을 싫어해요" },
      { "id": "990e8400-e29b-41d4-a716-446655440003", "text": "예체능을 시작하고 싶어요" },
      { "id": "990e8400-e29b-41d4-a716-446655440004", "text": "아이가 산만하고 집중을 잘 못해요" },
      { "id": "990e8400-e29b-41d4-a716-446655440005", "text": "영어를 언제 시작해야 할지 모르겠어요" },
      { "id": "990e8400-e29b-41d4-a716-446655440006", "text": "친구 관계가 어려운 것 같아요" },
      { "id": "990e8400-e29b-41d4-a716-446655440007", "text": "코딩 교육이 필요할까요?" },
      { "id": "990e8400-e29b-41d4-a716-446655440008", "text": "글씨를 잘 못 써요" }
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

## Rate Limiting 정책

| 대상 | 제한 | 설명 |
|------|------|------|
| 비로그인 사용자 | IP당 분 5회 | 남용 방지 |
| 로그인 사용자 | 사용자당 분 10회 | 일반 사용 |

초과 시 `429 Too Many Requests` 응답:

```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "요청 횟수를 초과했습니다. 잠시 후 다시 시도해주세요."
  }
}
```

---

## 개인정보 처리 원칙

- 아이 나이와 고민 내용만 수집 (최소 수집 원칙)
- 사용자 동의 시에만 서버에 저장 (품질 개선 목적). `consent: true`인 경우에만 요청/응답 데이터를 익명화하여 저장
- 동의하지 않은 경우 Claude API 호출 후 서버에 저장하지 않음
- 저장된 데이터는 익명화하여 30일간 보관 후 삭제
