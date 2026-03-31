# 육전 — 프로젝트 구조

## 구조 원칙
1. **프론트**: feature 기반 구조 (페이지/기능별 폴더)
2. **백엔드**: domain 기반 구조 (도메인별 models/schemas/router/service/repository)
3. **크롤러**: API 서버와 분리된 독립 스크립트
4. **CI/CD**: client/server 별도 워크플로
5. **API 계약**: docs/api/에 명세 문서 → 합의 후 개발

## 디렉토리 구조

```
dbrwjs/
├── .github/workflows/              # CI/CD (client/server 분리)
│   ├── ci-client.yml                # 프론트 lint, test, build
│   ├── ci-server.yml                # 백엔드 lint, test
│   ├── deploy-client.yml            # S3 + CloudFront 배포
│   └── deploy-server.yml            # EC2 배포
│
├── docs/                            # 기획 문서 + API 명세
│   ├── concept.md                   # 서비스 컨셉
│   ├── pages.md                     # 페이지 목록 & 화면 흐름
│   ├── team.md                      # 팀 구성 & 오너십 규칙
│   ├── tech-stack.md                # 기술 스택
│   ├── structure.md                 # 프로젝트 구조 (이 문서)
│   └── api/                         # API 명세 (합의 후 개발)
│       ├── academies.md
│       ├── reviews.md
│       ├── auth.md
│       ├── users.md
│       ├── ai.md
│       └── admin.md
│
├── client/                          # ── 프론트엔드 (Vite + React) ──
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── postcss.config.js
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── tsconfig.node.json
│   ├── eslint.config.js
│   ├── .env.example
│   │
│   ├── public/
│   │   ├── favicon.ico
│   │   ├── logo.svg
│   │   └── manifest.json
│   │
│   └── src/
│       ├── main.tsx                  # 엔트리 포인트
│       ├── App.tsx                   # 라우터 설정, 레이아웃 래퍼
│       ├── index.css                 # Tailwind 지시문, 글로벌 스타일
│       │
│       ├── routes/                   # 라우트 정의
│       │   ├── index.tsx             # createBrowserRouter 설정
│       │   ├── guards.tsx            # AuthGuard, AdminGuard
│       │   └── OAuthCallback.tsx     # /oauth/kakao/callback, /oauth/naver/callback 처리
│       │
│       ├── layouts/                  # 페이지 셸
│       │   ├── MainLayout.tsx        # BottomNav + Outlet (사용자)
│       │   ├── AdminLayout.tsx       # 사이드바 + Outlet (관리자)
│       │   └── BottomNav.tsx         # 홈 / 검색 / MY (3탭)
│       │
│       ├── features/                 # ★ 기능별 모듈
│       │   ├── home/
│       │   │   ├── HomePage.tsx
│       │   │   ├── components/       # SearchBar, CategoryChips, AiBanner,
│       │   │   │                     # PopularAcademies, RecentReviews
│       │   │   └── hooks/
│       │   │
│       │   ├── search/
│       │   │   ├── SearchPage.tsx
│       │   │   ├── components/       # FilterBar, MapView, BottomSheet,
│       │   │   │                     # AcademyCard, AcademyList, MapPinCard,
│       │   │   │                     # ViewToggle, CategoryGrid
│       │   │   └── hooks/
│       │   │
│       │   ├── academy/
│       │   │   ├── AcademyDetailPage.tsx
│       │   │   ├── WriteReviewPage.tsx
│       │   │   ├── components/       # AcademyHeader, ImageCarousel, ActionButtons,
│       │   │   │                     # CostInfo, OperationInfo, MiniMap,
│       │   │   │                     # ReviewSection, ReviewItem,
│       │   │   │                     # StarRatingInput, PhotoUpload
│       │   │   └── hooks/
│       │   │
│       │   ├── ai/
│       │   │   ├── AiRecommendPage.tsx
│       │   │   ├── components/       # ConcernInput, SuggestedChips,
│       │   │   │                     # RecommendResult, Disclaimer
│       │   │   └── hooks/
│       │   │
│       │   ├── auth/
│       │   │   ├── LoginPage.tsx
│       │   │   ├── components/       # OAuthButton, LoginPromptSheet
│       │   │   └── hooks/
│       │   │
│       │   ├── my/
│       │   │   ├── MyPage.tsx
│       │   │   ├── ChildProfilePage.tsx
│       │   │   ├── components/       # MyReviews, SavedAcademies, ChildForm
│       │   │   └── hooks/
│       │   │
│       │   └── admin/
│       │       ├── AdminLoginPage.tsx
│       │       ├── DashboardPage.tsx
│       │       ├── AcademyManagePage.tsx
│       │       ├── AcademyFormPage.tsx
│       │       ├── BusinessRequestsPage.tsx
│       │       ├── ReviewManagePage.tsx
│       │       ├── components/       # StatsCard, DataTable, AcademyForm, RequestActions
│       │       └── hooks/
│       │
│       ├── stores/                   # Zustand 스토어
│       │   ├── locationStore.ts      # 현재 동/구, 좌표
│       │   ├── searchStore.ts        # 검색어, 필터, 결과 캐시
│       │   ├── authStore.ts          # 사용자 정보, 토큰, 로그인 상태
│       │   ├── childStore.ts         # 자녀 프로필 (나이, 학년)
│       │   ├── bookmarkStore.ts      # 저장한 교육기관 목록, 저장/해제
│       │   └── uiStore.ts            # 뷰 모드, 바텀시트 상태
│       │
│       ├── shared/                   # 공용 (2개+ feature에서 사용)
│       │   ├── components/           # LocationPicker, FilterSheet, ImageViewer,
│       │   │                         # ConfirmDialog, Toast, Spinner, EmptyState,
│       │   │                         # ErrorBoundary
│       │   ├── hooks/                # useGeolocation, useInfiniteScroll,
│       │   │                         # useDebounce
│       │   └── utils/                # formatters, validators, storage
│       │
│       ├── api/                      # API 클라이언트
│       │   ├── client.ts             # fetch 인스턴스, 인터셉터
│       │   ├── academies.ts
│       │   ├── reviews.ts
│       │   ├── auth.ts
│       │   ├── users.ts
│       │   ├── ai.ts
│       │   └── admin.ts
│       │
│       └── types/                    # TypeScript 타입
│           ├── academy.ts
│           ├── review.ts
│           ├── user.ts
│           ├── child.ts
│           ├── ai.ts
│           └── api.ts                # 공통 API 응답 타입
│
├── server/                          # ── 백엔드 (FastAPI) ──
│   ├── pyproject.toml                # 의존성 (uv/poetry)
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── .env.example
│   │
│   ├── alembic/                     # DB 마이그레이션
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 앱, 미들웨어, CORS
│   │   ├── config.py                # 설정 (pydantic-settings)
│   │   ├── database.py              # Engine, SessionLocal, Base
│   │   ├── dependencies.py          # get_db, get_current_user
│   │   │
│   │   ├── domains/                 # ★ 도메인별 모듈
│   │   │   ├── academy/
│   │   │   │   ├── models.py        # Academy, Category 모델
│   │   │   │   ├── schemas.py       # Pydantic 요청/응답 스키마
│   │   │   │   ├── router.py        # /api/academies 엔드포인트
│   │   │   │   ├── service.py       # 비즈니스 로직
│   │   │   │   └── repository.py    # DB 쿼리
│   │   │   │
│   │   │   ├── review/              # 동일 구조
│   │   │   ├── user/                # User, Child 모델 포함
│   │   │   ├── auth/
│   │   │   │   ├── schemas.py
│   │   │   │   ├── router.py        # /api/auth/kakao, /api/auth/naver
│   │   │   │   ├── service.py       # OAuth 플로우, JWT
│   │   │   │   └── providers/       # kakao.py, naver.py
│   │   │   │
│   │   │   ├── ai/
│   │   │   │   ├── schemas.py
│   │   │   │   ├── router.py        # /api/ai/recommend
│   │   │   │   ├── service.py       # Claude API 연동
│   │   │   │   └── prompts.py       # 프롬프트 템플릿
│   │   │   │
│   │   │   └── admin/               # /api/admin/* 엔드포인트
│   │   │
│   │   └── common/
│   │       ├── exceptions.py        # 커스텀 HTTP 예외
│   │       ├── pagination.py        # 페이지네이션
│   │       ├── security.py          # JWT 인코드/디코드
│   │       └── constants.py         # Enum, 카테고리 슬러그
│   │
│   ├── crawlers/                    # 크롤링 (독립 실행)
│   │   ├── base.py                  # 베이스 크롤러 클래스
│   │   ├── academy_crawler.py
│   │   └── pipelines.py             # 데이터 정제, DB 삽입
│   │
│   └── tests/
│       ├── conftest.py              # 테스트 픽스처
│       ├── test_academy.py
│       ├── test_review.py
│       ├── test_auth.py
│       ├── test_ai.py
│       └── test_admin.py
│
├── docker-compose.yml               # 로컬 개발용 (PostgreSQL)
├── .gitignore
├── .editorconfig
└── README.md
```

## 설계 근거

| 결정 | 이유 |
|------|------|
| feature 기반 프론트 구조 | pages.md의 각 페이지가 하나의 feature에 매핑, 팀원 독립 작업 가능 |
| stores 전역 위치 | locationStore, authStore, bookmarkStore 등 여러 feature에서 공유 |
| domain 기반 백엔드 구조 | 도메인별 models→repository→service→router 레이어 분리 |
| 크롤러 분리 | API 서버와 별도 프로세스로 실행/스케줄링 |
| docs/api/ 계약서 | team.md 규칙: "API 명세 합의 없이 개발 착수 금지" |
| shared/ 제한 | 2개 이상 feature에서 사용하는 코드만 배치 |
| client/server 코드 공유 없음 | TypeScript ↔ Python 런타임 공유 불가 |
| category → search 통합 | 카테고리 탐색은 별도 페이지가 아닌 검색 필터로 처리, feature 수 축소 |
