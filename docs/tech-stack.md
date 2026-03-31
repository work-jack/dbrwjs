# 육전 — 기술 스택

## 프론트엔드
- **프레임워크**: Vite + React
- **스타일링**: Tailwind CSS
- **상태관리**: Zustand
- **데이터 페칭**: TanStack Query (React Query)
- **지도**: 카카오맵 API
- **바텀시트**: vaul
- **가상 스크롤**: @tanstack/react-virtual

## 백엔드
- **프레임워크**: FastAPI
- **ORM**: SQLAlchemy
- **인증**: 카카오/네이버 OAuth

## 데이터베이스
- **DB**: PostgreSQL (AWS RDS)

## AI
- **Claude API** (Python SDK) — 아이 맞춤 추천 기능

## 크롤링
- **Python**: BeautifulSoup / Scrapy

## 배포 (AWS)
- **프론트**: S3 + CloudFront
- **백엔드**: EC2
- **DB**: RDS (PostgreSQL)
- **도메인/SSL**: Route53 + ACM

## 선택 이유
- 검색 유입보다 플랫폼 자체 사용이 목적 → SSR(Next.js) 불필요, Vite+React 선택
- FastAPI/AWS는 사용자 기존 경험 기반 선택
- 카카오맵은 국내 서비스 최적
- TanStack Query: 서버 상태 캐싱, 자동 재검증, 무한스크롤 지원
- vaul: 모바일 친화적 드래그 바텀시트, 경량
- @tanstack/react-virtual: 리뷰 무한스크롤, 검색 결과 대량 렌더링 최적화
