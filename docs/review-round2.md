# 육전 — 2차 상호 검토 결과

## 검토 참여: 8명 전원

---

## 🔴 필수 수정 (블로커)

### 크롤링 (가장 심각)
1. **pipeline.py와 크롤러 인터페이스 완전 불일치** — 크롤러들이 BaseCrawler를 상속하지 않고, runner.py가 DB upsert를 하지 않음. 크롤링해도 데이터가 DB에 안 들어감 (DATA-01)
2. **trust_scorer.py NameError** — `all_sources` → `all_sources_set` 변수명 오류 (DATA-02)
3. **find_duplicate 전체 테이블 스캔** — 매 레코드마다 전체 academies SELECT. 수만 건 시 크롤링 불가 (DATA-12)

### 프론트엔드
4. **Pagination 응답 구조 불일치** — 백엔드 `data.pagination.total_count` vs 프론트 `data.total_count`. 검색 결과 총 개수가 항상 0 (BE/FE)
5. **Error Boundary 없음** — 렌더링 에러 시 전체 앱 흰 화면 크래시 (FE)
6. **토큰 리프레시 미구현** — 401 시 바로 로그아웃. 1시간마다 강제 로그아웃됨 (FE)

### 기능
7. **리뷰 삭제 버튼 없음** — API는 있으나 UI에 삭제 버튼 미구현 (PM)
8. **사진 첨부 기능 완전 누락** — spec에 정의되어 있으나 코드 없음 (PM)
9. **검색/리뷰 페이지네이션 미구현** — 첫 페이지 결과만 표시 (PM)

### 보안
10. **카카오 OAuth CSRF 보호 누락** — state 파라미터 없음 (PM)

### 인프라
11. **CI mypy가 crawlers/ 검사 안 함** — NameError 등 타입 에러가 CI 통과 (OPS-03)
12. **환경변수 이중 관리** — crawlers/config.py vs app/config.py 혼선 (OPS-07)

---

## 🟡 권장 수정

### 기능/UX
- 바텀시트 드래그 인터랙션 미구현 (UI만 있음)
- 하단 네비 + 하단 고정 CTA 버튼 z-index 겹침
- 마이페이지 리뷰/저장 목록 페이지네이션 없음
- 홈 RecentReviews 카드 탭 시 학원 상세로 이동 안 됨
- BottomNav 아이콘이 이모지 → SVG 교체 권장
- 페이지 전환 애니메이션 없음
- 위치 권한 거부 시 수동 입력 fallback 미구현

### 백엔드
- toggleSaveAcademy 응답 필드 불일치 (is_saved vs saved)
- recent_reviews 상세 API 미구현 (TODO)
- SECRET_KEY 기본값 프로덕션 위험
- Rate limiting 미들웨어 없음
- Request logging 미들웨어 없음
- OAuth 에러 핸들링 너무 포괄적

### 크롤링
- NEIS_API_KEY vs DATA_GO_KR_API_KEY 혼선 정리
- config.py RateLimitConfig 실제 미적용
- 429 재시도 횟수 제한 없음 (무한 루프 가능)
- DB upsert 트랜잭션 미사용
- 단일 소스만으로는 active 불가한 점수 체계 재검토
- .env.example에 크롤링 API 키 항목 누락
- HagwonnaraCrawler raw_data 미설정 (source_hash 무의미)

### 인프라
- Docker Compose에 서버 서비스 없음
- CI에 PostgreSQL 없어 통합 테스트 불가
- 크롤링 스케줄링 방안 없음
- 크롤링 결과 알림 없음
- 크롤링 테스트 0건

---

## 🟢 긍정적

- 핵심 사용자 흐름(검색→상세→전화) 3탭 이내 완성
- JWT 구현 체계적 (access/refresh, rotation, family breach detection)
- 터치 타겟 44px+ 전 페이지 준수
- 로딩/빈/에러 상태 처리 대부분 완비
- Lazy loading + 코드 스플리팅 적용
- Haversine + bounding box 위치 검색 최적화
- 파서들(주소, 카테고리, 비용, 전화) 구현 품질 좋음
- API URL 및 인증 방식 모두 정확
- Safe area 대응 완료

---

## 수정 우선순위

| 순위 | 이슈 | 영향 |
|------|------|------|
| 1 | 크롤링 pipeline↔크롤러 인터페이스 통합 | 크롤링 자체가 안 됨 |
| 2 | Pagination 응답 구조 통일 | 검색 페이지네이션 깨짐 |
| 3 | Error Boundary 추가 | 앱 크래시 방지 |
| 4 | 토큰 리프레시 구현 | 1시간마다 로그아웃 |
| 5 | trust_scorer NameError 수정 | 크롤링 시 DEBUG 크래시 |
| 6 | find_duplicate SQL 인덱스화 | 크롤링 성능 |
| 7 | CI mypy 범위 확장 | 타입 에러 CI 통과 방지 |
| 8 | 환경변수 관리 통합 | 혼선 해소 |
| 9 | 리뷰 삭제/페이지네이션 | 기능 완성 |
| 10 | 검색 무한스크롤 | 기능 완성 |
