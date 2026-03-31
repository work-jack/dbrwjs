import { useNavigate } from 'react-router-dom'

function generateState(): string {
  return Math.random().toString(36).substring(2, 15)
}

function handleKakaoLogin() {
  const clientId = import.meta.env.VITE_KAKAO_CLIENT_ID
  const redirectUri = `${window.location.origin}/oauth/kakao/callback`
  const state = generateState()
  sessionStorage.setItem('oauth_kakao_state', state)
  const url = `https://kauth.kakao.com/oauth/authorize?client_id=${clientId}&redirect_uri=${encodeURIComponent(redirectUri)}&response_type=code&state=${state}`
  window.location.href = url
}

function handleNaverLogin() {
  const clientId = import.meta.env.VITE_NAVER_CLIENT_ID
  const redirectUri = `${window.location.origin}/oauth/naver/callback`
  const state = generateState()
  sessionStorage.setItem('oauth_naver_state', state)
  const url = `https://nid.naver.com/oauth2.0/authorize?client_id=${clientId}&redirect_uri=${encodeURIComponent(redirectUri)}&response_type=code&state=${state}`
  window.location.href = url
}

export default function LoginPage() {
  const navigate = useNavigate()

  const handleSkip = () => {
    if (window.history.length > 1) {
      navigate(-1)
    } else {
      navigate('/')
    }
  }

  return (
    <div className="flex min-h-dvh flex-col items-center justify-center px-6">
      {/* Logo / Title */}
      <div className="flex flex-col items-center">
        <span className="text-5xl">🎓</span>
        <h1 className="mt-3 text-2xl font-bold text-gray-900">육전</h1>
        <p className="mt-1 text-sm text-gray-400">육아정보전쟁</p>
      </div>

      {/* Description */}
      <p className="mt-8 text-center text-sm leading-relaxed text-gray-600">
        리뷰와 저장 기능을 이용하려면
        <br />
        로그인하세요
      </p>

      {/* Buttons */}
      <div className="mt-8 flex w-full max-w-[320px] flex-col gap-3">
        <button
          type="button"
          onClick={handleKakaoLogin}
          className="flex min-h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-[#FEE500] text-[15px] font-semibold text-[#191919] active:brightness-95"
        >
          <svg className="h-5 w-5" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 3C6.48 3 2 6.36 2 10.44c0 2.62 1.75 4.93 4.38 6.24l-1.12 4.1a.3.3 0 00.46.33l4.78-3.18c.49.06.99.1 1.5.1 5.52 0 10-3.36 10-7.59C22 6.36 17.52 3 12 3z" />
          </svg>
          카카오로 시작하기
        </button>

        <button
          type="button"
          onClick={handleNaverLogin}
          className="flex min-h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-[#03C75A] text-[15px] font-semibold text-white active:brightness-95"
        >
          <svg className="h-5 w-5" viewBox="0 0 24 24" fill="currentColor">
            <path d="M16.27 3H7.73A4.73 4.73 0 003 7.73v8.54A4.73 4.73 0 007.73 21h8.54A4.73 4.73 0 0021 16.27V7.73A4.73 4.73 0 0016.27 3zm-1.3 12.96h-2.14l-2.85-4.24v4.24H7.84V8.04h2.14l2.85 4.24V8.04h2.14v7.92z" />
          </svg>
          네이버로 시작하기
        </button>
      </div>

      {/* Skip link */}
      <button
        type="button"
        onClick={handleSkip}
        className="mt-6 min-h-[44px] text-sm text-gray-400 underline underline-offset-2"
      >
        로그인 없이 둘러보기
      </button>
    </div>
  )
}
