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
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gradient-to-br from-orange-100 to-amber-100">
          <svg viewBox="0 0 64 64" className="h-14 w-14">
            <circle cx="32" cy="28" r="14" fill="#FF8A65"/>
            <circle cx="32" cy="28" r="11" fill="#FFCC80"/>
            <circle cx="28" cy="26" r="2" fill="#5D4037"/>
            <circle cx="36" cy="26" r="2" fill="#5D4037"/>
            <path d="M27 31 Q32 36 37 31" fill="none" stroke="#5D4037" strokeWidth="1.8" strokeLinecap="round"/>
            <path d="M20 22 Q24 12 32 12 Q40 12 44 22" fill="#8D6E63"/>
            <path d="M26 46 C26 43 30 41 32 44 C34 41 38 43 38 46 C38 50 32 54 32 54 C32 54 26 50 26 46Z" fill="#EF5350" opacity="0.85"/>
          </svg>
        </div>
        <h1 className="mt-4 text-3xl font-extrabold text-orange-600">육전</h1>
        <p className="mt-1 text-sm text-orange-400">육아정보전쟁</p>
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
