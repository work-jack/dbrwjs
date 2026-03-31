import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { loginWithKakao, loginWithNaver } from '@/api/auth'
import Spinner from '@/shared/components/Spinner'

export default function OAuthCallback() {
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams] = useSearchParams()
  const [error, setError] = useState<string | null>(null)
  const login = useAuthStore((s) => s.login)

  useEffect(() => {
    const code = searchParams.get('code')
    if (!code) {
      navigate('/login', { replace: true })
      return
    }

    const isKakao = location.pathname.includes('/kakao/')
    const isNaver = location.pathname.includes('/naver/')

    async function handleLogin() {
      try {
        if (isKakao) {
          const state = searchParams.get('state') ?? ''
          const savedState = sessionStorage.getItem('oauth_kakao_state')
          sessionStorage.removeItem('oauth_kakao_state')
          if (!savedState || state !== savedState) {
            setError('잘못된 인증 요청입니다. 다시 시도해주세요.')
            return
          }
          const redirectUri = `${window.location.origin}/oauth/kakao/callback`
          const res = await loginWithKakao(code!, redirectUri)
          const d = res.data
          login(d.user, { access_token: d.access_token, refresh_token: d.refresh_token, expires_in: d.expires_in })
        } else if (isNaver) {
          const state = searchParams.get('state') ?? ''
          const savedState = sessionStorage.getItem('oauth_naver_state')
          sessionStorage.removeItem('oauth_naver_state')
          if (!savedState || state !== savedState) {
            setError('잘못된 인증 요청입니다. 다시 시도해주세요.')
            return
          }
          const redirectUri = `${window.location.origin}/oauth/naver/callback`
          const res = await loginWithNaver(code!, state, redirectUri)
          const d = res.data
          login(d.user, { access_token: d.access_token, refresh_token: d.refresh_token, expires_in: d.expires_in })
        } else {
          setError('알 수 없는 로그인 방식입니다.')
          return
        }

        const returnUrl = sessionStorage.getItem('returnUrl') || '/'
        sessionStorage.removeItem('returnUrl')
        navigate(returnUrl, { replace: true })
      } catch {
        setError('로그인에 실패했습니다. 다시 시도해주세요.')
      }
    }

    handleLogin()
  }, [searchParams, location.pathname, navigate, login])

  if (error) {
    return (
      <div className="flex min-h-dvh flex-col items-center justify-center gap-4 px-4">
        <p className="text-sm text-red-500">{error}</p>
        <button
          type="button"
          onClick={() => navigate('/login', { replace: true })}
          className="min-h-[44px] rounded-xl bg-blue-500 px-6 py-2 text-sm font-medium text-white active:bg-blue-600"
        >
          다시 시도
        </button>
      </div>
    )
  }

  return (
    <div className="flex min-h-dvh flex-col items-center justify-center gap-3">
      <Spinner className="h-8 w-8" />
      <p className="text-sm text-gray-500">로그인 처리 중...</p>
    </div>
  )
}
