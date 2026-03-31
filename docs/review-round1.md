# 육전 — 1차 상호 검토 결과

## 검토 참여: 8명 전원 (PM, UI/UX, 프론트엔드, 백엔드, 데이터, AI, QA, DevOps)

---

## 🔴 필수 수정 (공통/치명적 이슈)

### 1. ID 타입 불일치 (PM, 백엔드, QA)
- DB: 모든 PK가 `UUID`
- API 명세: `"id": 1` (int)로 표기
- **조치**: 모든 API 명세의 ID를 UUID(string)로 통일

### 2. 카테고리 slug 불일치 (PM, 데이터, AI, QA)
- DB 시드: `arts-sports`, `language-development`
- API 명세: `art`, `language_dev`, `physical`
- AI 프롬프트, 크롤링 매핑, 검색 연동 모두에 영향
- **조치**: 하나의 slug 규칙으로 통일 (하이픈 vs 언더스코어)

### 3. 카테고리 단수/복수 불일치 (PM)
- DB: `academy_categories` N:M (복수 카테고리)
- API 응답: `category` 단일 객체
- **조치**: `categories: []` 배열로 변경

### 4. 회원탈퇴 CASCADE vs 익명화 모순 (PM, 백엔드)
- API: "리뷰 익명 처리"
- DB: `ON DELETE CASCADE` (리뷰 삭제됨)
- **조치**: `ON DELETE SET NULL` + `user_id` nullable로 변경

### 5. AI 개인정보 저장 정책 모순 (PM, AI)
- `ai.md`: "고민 내용 서버에 저장하지 않음"
- DB: `ai_recommendations.concern_text NOT NULL`
- **조치**: 정책 통일 (저장하되 동의 기반 + 보존 기간 명시, 또는 컬럼 제거)

### 6. 관리자 비밀번호 컬럼 누락 (백엔드)
- API: 관리자 이메일/비밀번호 로그인
- DB: `users` 테이블에 `password_hash` 없음
- **조치**: 별도 `admin_users` 테이블 또는 `password_hash` 컬럼 추가

### 7. Refresh Token 저장소 미정의 (백엔드)
- API: Token Rotation + 로그아웃 시 무효화
- DB: `refresh_tokens` 테이블 없음
- **조치**: `refresh_tokens` 테이블 추가 또는 Redis 도입

### 8. ENUM 불일치 (PM, 백엔드, QA)
- `academy_status`: API에 `pending` 있으나 DB에 없음
- `review_status`: API에 `reported`, `cleared` 있으나 DB에 없음
- **조치**: DB ENUM 확장 또는 API 설계를 DB에 맞춤

### 9. 업체 요청 제출 API 부재 (PM)
- 관리자가 요청을 처리하는 API는 있으나, 업체가 요청을 제출하는 Public API 없음
- **조치**: `POST /api/v1/business-requests` 엔드포인트 추가

### 10. OAuth callback 라우트 누락 (프론트엔드)
- `/oauth/kakao/callback`, `/oauth/naver/callback` 라우트가 pages.md에 없음
- **조치**: 라우트 목록에 추가

### 11. 이미지 업로드/저장 전략 미정의 (백엔드, DevOps)
- S3 버킷 구조, CDN 연동, presigned URL vs 직접 업로드 미정
- **조치**: 이미지 저장 전략 문서 작성

### 12. EC2 배포 전략 미정의 (DevOps)
- 배포 방식(Docker? CodeDeploy?), 무중단 배포, 롤백 전략 없음
- **조치**: 배포 아키텍처 문서 작성

### 13. HTTPS 처리 방식 미정의 (DevOps)
- ALB 사용 여부에 따라 비용/구성 달라짐
- **조치**: ALB + ACM 구성 결정

### 14. 크롤러 실행 환경 미정의 (DevOps)
- EC2 cron? Lambda? ECS Task? 백엔드 서버 리소스 점유 위험
- **조치**: 크롤러 실행 환경 결정

---

## 🟡 권장 수정 (개선 권장)

### 구조/설계
- 카테고리 탐색(U9) → 검색결과(U2)에 통합 (UI/UX)
- 전체 리뷰(U10) → 상세(U3) 내 무한스크롤로 통합 (UI/UX)
- AI추천 탭 → 홈 배너에서 진입, 바텀 네비 3탭으로 축소 (UI/UX)
- `childStore` → `authStore`에 통합 (프론트)
- `category` feature → `search` feature에 통합 (프론트)

### 기술적 보강
- TanStack Query 도입 — 서버 상태 캐싱, 중복 요청 방지 (프론트)
- `useKakaoMap` 공용 훅 — SDK 로딩 + 맵 인스턴스 관리 (프론트)
- `useAuth` 공용 훅 — 인증 상태 + 토큰 갱신 (프론트)
- API client 401 인터셉터 — 자동 토큰 갱신 + 큐잉 (프론트)
- 검색 리스트 가상 스크롤 — react-virtuoso 등 (프론트)
- `Skeleton` 로딩 컴포넌트 추가 (프론트)
- `StarRating` 표시 컴포넌트 → shared로 이동 (프론트)
- 바텀시트 라이브러리 선정 — vaul 또는 react-spring-bottom-sheet (프론트)
- SSE 스트리밍 — AI 응답 UX 개선 (AI)
- PostGIS 전환 검토 — 대량 데이터 시 거리 검색 성능 (백엔드)
- 커서 기반 페이지네이션 — 무한 스크롤 UI에 적합 (백엔드)
- 주소 trigram 인덱스 추가 (백엔드)

### 데이터
- 크롤링 메타데이터 컬럼 추가: `crawled_at`, `source_url`, `source_hash` (데이터)
- 중복 제거 전략 문서화: phone+address 또는 사업자번호 (데이터)
- `target_ages` → `age_min`/`age_max` 정수 컬럼 추가 (데이터)
- 크롤링 파이프라인 아키텍처 문서 작성 (데이터)
- `business_requests.request_data` JSONB 검증 규칙 정의 (데이터)

### UX 보강
- 위치 권한 거부 시 fallback UX (UI/UX)
- 각 페이지별 로딩/빈/에러 상태 정의 (UI/UX)
- 원탭 액션 버튼 → 하단 sticky 이동 (thumb zone) (UI/UX)
- 리뷰 글자 수 실시간 카운터 (UI/UX)
- 지도 핀 클러스터링 정책 (UI/UX)
- 이미지 업로드 시 클라이언트 리사이즈/압축 (프론트, UI/UX)
- AI Rate Limit 초과 시 카운트다운 + 로그인 유도 (UI/UX)

### 운영
- 모니터링/로깅 전략 (Sentry, CloudWatch) (DevOps)
- DB 백업 전략 (DevOps)
- 스테이징 환경 구성 정의 (DevOps)
- 환경변수 관리 도구 결정 (AWS Secrets Manager 등) (DevOps)
- Rate Limiting 전체 API 확대 (백엔드)
- CORS 환경별 설정 문서화 (백엔드)
- AI 프롬프트 설계 가이드라인 문서화 (AI)
- Claude API 비용 상한선 설정 (AI)
- 테스트 시드 데이터 전략 정의 (QA)
- 모바일 브라우저 최소 지원 버전 정의 (QA)
- MVP 우선순위 정의 (PM)

---

## 🟢 긍정적 (잘 된 부분)

- 3탭으로 전화까지 도달하는 최소 터치 플로우
- 바텀시트 적극 활용으로 컨텍스트 유지
- 비로그인 탐색 허용 정책
- 스마트 기본값 설계 (위치 자동감지, 자녀 나이 필터링)
- DB 스키마 완성도 (소프트 삭제, 평점 캐시 트리거, 인덱스 전략)
- API 공통 응답 형식 통일
- 팀 오너십 규칙 명확
- feature 기반 프론트 + domain 기반 백엔드 구조
- 지도용 경량 API (`/academies/map`) 분리
- `academy_source` ENUM으로 데이터 출처 추적
- 주소 3단계 파싱 구조
- Refresh Token Rotation 보안 설계
- CI/CD 프론트/백엔드 분리 워크플로

---

## 수정 우선순위

| 순위 | 이슈 | 영향 범위 |
|------|------|-----------|
| 1 | ID 타입 통일 (UUID) | 전체 API 명세 |
| 2 | 카테고리 slug 통일 | DB, API, AI, 크롤링 |
| 3 | 카테고리 복수 반환 | API, 프론트 |
| 4 | CASCADE → SET NULL | DB 스키마 |
| 5 | ENUM 불일치 해소 | DB, API |
| 6 | Refresh Token 테이블 | DB 스키마 |
| 7 | 관리자 인증 구조 | DB 스키마 |
| 8 | 업체 요청 API 추가 | API 명세 |
| 9 | 이미지 저장 전략 | 인프라, API |
| 10 | 배포 아키텍처 | 인프라 |
