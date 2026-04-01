import { createBrowserRouter } from 'react-router-dom'
import { lazy, Suspense } from 'react'
import MainLayout from '@/layouts/MainLayout'
import AdminLayout from '@/layouts/AdminLayout'
import { AuthGuard, AdminGuard } from './guards'
import Spinner from '@/shared/components/Spinner'
import ErrorBoundary from '@/shared/components/ErrorBoundary'
import RouteErrorFallback from '@/shared/components/RouteErrorFallback'

// Lazy-loaded pages
const HomePage = lazy(() => import('@/features/home/HomePage'))
const SearchPage = lazy(() => import('@/features/search/SearchPage'))
const AcademyDetailPage = lazy(() => import('@/features/academy/AcademyDetailPage'))
const WriteReviewPage = lazy(() => import('@/features/academy/WriteReviewPage'))
const AiRecommendPage = lazy(() => import('@/features/ai/AiRecommendPage'))
const LoginPage = lazy(() => import('@/features/auth/LoginPage'))
const MyPage = lazy(() => import('@/features/my/MyPage'))
const ChildProfilePage = lazy(() => import('@/features/my/ChildProfilePage'))
const OAuthCallback = lazy(() => import('./OAuthCallback'))

// Admin pages
const AdminLoginPage = lazy(() => import('@/features/admin/AdminLoginPage'))
const DashboardPage = lazy(() => import('@/features/admin/DashboardPage'))
const AcademyManagePage = lazy(() => import('@/features/admin/AcademyManagePage'))
const AcademyFormPage = lazy(() => import('@/features/admin/AcademyFormPage'))
const BusinessRequestsPage = lazy(() => import('@/features/admin/BusinessRequestsPage'))
const ReviewManagePage = lazy(() => import('@/features/admin/ReviewManagePage'))
const OwnerClaimsPage = lazy(() => import('@/features/admin/OwnerClaimsPage'))

function SuspenseWrapper({ children }: { children: React.ReactNode }) {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-[50dvh] items-center justify-center">
          <Spinner className="h-8 w-8" />
        </div>
      }
    >
      {children}
    </Suspense>
  )
}

export const router = createBrowserRouter([
  // User pages with MainLayout
  {
    element: (
      <ErrorBoundary>
        <MainLayout />
      </ErrorBoundary>
    ),
    errorElement: <RouteErrorFallback />,
    children: [
      {
        path: '/',
        element: (
          <SuspenseWrapper>
            <HomePage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/search',
        element: (
          <SuspenseWrapper>
            <SearchPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/academy/:id',
        element: (
          <SuspenseWrapper>
            <AcademyDetailPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/ai',
        element: (
          <SuspenseWrapper>
            <AiRecommendPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/login',
        element: (
          <SuspenseWrapper>
            <LoginPage />
          </SuspenseWrapper>
        ),
      },
      // Auth-protected user pages
      {
        path: '/academy/:id/review',
        element: (
          <AuthGuard>
            <SuspenseWrapper>
              <WriteReviewPage />
            </SuspenseWrapper>
          </AuthGuard>
        ),
      },
      {
        path: '/my',
        element: (
          <AuthGuard>
            <SuspenseWrapper>
              <MyPage />
            </SuspenseWrapper>
          </AuthGuard>
        ),
      },
      {
        path: '/my/child',
        element: (
          <AuthGuard>
            <SuspenseWrapper>
              <ChildProfilePage />
            </SuspenseWrapper>
          </AuthGuard>
        ),
      },
    ],
  },

  // OAuth callbacks (no layout)
  {
    path: '/oauth/kakao/callback',
    element: (
      <SuspenseWrapper>
        <OAuthCallback />
      </SuspenseWrapper>
    ),
  },
  {
    path: '/oauth/naver/callback',
    element: (
      <SuspenseWrapper>
        <OAuthCallback />
      </SuspenseWrapper>
    ),
  },

  // Admin login (no admin layout)
  {
    path: '/admin/login',
    element: (
      <SuspenseWrapper>
        <AdminLoginPage />
      </SuspenseWrapper>
    ),
  },

  // Admin pages with AdminLayout
  {
    element: (
      <ErrorBoundary>
        <AdminGuard>
          <AdminLayout />
        </AdminGuard>
      </ErrorBoundary>
    ),
    errorElement: <RouteErrorFallback />,
    children: [
      {
        path: '/admin',
        element: (
          <SuspenseWrapper>
            <DashboardPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/academies',
        element: (
          <SuspenseWrapper>
            <AcademyManagePage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/academies/new',
        element: (
          <SuspenseWrapper>
            <AcademyFormPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/academies/:id/edit',
        element: (
          <SuspenseWrapper>
            <AcademyFormPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/requests',
        element: (
          <SuspenseWrapper>
            <BusinessRequestsPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/reviews',
        element: (
          <SuspenseWrapper>
            <ReviewManagePage />
          </SuspenseWrapper>
        ),
      },
      {
        path: '/admin/owner-claims',
        element: (
          <SuspenseWrapper>
            <OwnerClaimsPage />
          </SuspenseWrapper>
        ),
      },
    ],
  },
])
