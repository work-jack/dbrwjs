import { Drawer } from 'vaul'

function generateState(): string {
  return Math.random().toString(36).substring(2, 15)
}

function handleKakaoLogin() {
  const clientId = import.meta.env.VITE_KAKAO_CLIENT_ID
  const redirectUri = `${window.location.origin}/oauth/kakao/callback`
  sessionStorage.setItem(
    'returnUrl',
    window.location.pathname + window.location.search
  )
  const url = `https://kauth.kakao.com/oauth/authorize?client_id=${clientId}&redirect_uri=${encodeURIComponent(redirectUri)}&response_type=code`
  window.location.href = url
}

function handleNaverLogin() {
  const clientId = import.meta.env.VITE_NAVER_CLIENT_ID
  const redirectUri = `${window.location.origin}/oauth/naver/callback`
  const state = generateState()
  sessionStorage.setItem('oauth_naver_state', state)
  sessionStorage.setItem(
    'returnUrl',
    window.location.pathname + window.location.search
  )
  const url = `https://nid.naver.com/oauth2.0/authorize?client_id=${clientId}&redirect_uri=${encodeURIComponent(redirectUri)}&response_type=code&state=${state}`
  window.location.href = url
}

interface LoginPromptSheetProps {
  open: boolean
  onClose: () => void
}

export default function LoginPromptSheet({
  open,
  onClose,
}: LoginPromptSheetProps) {
  return (
    <Drawer.Root open={open} onOpenChange={(o) => !o && onClose()}>
      <Drawer.Portal>
        <Drawer.Overlay className="fixed inset-0 z-50 bg-black/40" />
        <Drawer.Content className="fixed inset-x-0 bottom-0 z-50 flex flex-col rounded-t-2xl bg-white pb-[env(safe-area-inset-bottom,16px)]">
          <div className="mx-auto mt-3 h-1 w-10 rounded-full bg-gray-300" />
          <Drawer.Title className="mt-4 text-center text-lg font-bold text-gray-900">
            로그인이 필요합니다
          </Drawer.Title>
          <p className="mt-2 text-center text-sm text-gray-500">
            리뷰와 저장 기능을 이용하려면 로그인하세요
          </p>

          <div className="mt-6 flex flex-col gap-3 px-6">
            <button
              type="button"
              onClick={handleKakaoLogin}
              className="flex min-h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-[#FEE500] text-[15px] font-semibold text-[#191919] active:brightness-95"
            >
              <svg
                className="h-5 w-5"
                viewBox="0 0 24 24"
                fill="currentColor"
              >
                <path d="M12 3C6.48 3 2 6.36 2 10.44c0 2.62 1.75 4.93 4.38 6.24l-1.12 4.1a.3.3 0 00.46.33l4.78-3.18c.49.06.99.1 1.5.1 5.52 0 10-3.36 10-7.59C22 6.36 17.52 3 12 3z" />
              </svg>
              카카오로 시작하기
            </button>

            <button
              type="button"
              onClick={handleNaverLogin}
              className="flex min-h-[48px] w-full items-center justify-center gap-2 rounded-xl bg-[#03C75A] text-[15px] font-semibold text-white active:brightness-95"
            >
              <svg
                className="h-5 w-5"
                viewBox="0 0 24 24"
                fill="currentColor"
              >
                <path d="M16.27 3H7.73A4.73 4.73 0 003 7.73v8.54A4.73 4.73 0 007.73 21h8.54A4.73 4.73 0 0021 16.27V7.73A4.73 4.73 0 0016.27 3zm-1.3 12.96h-2.14l-2.85-4.24v4.24H7.84V8.04h2.14l2.85 4.24V8.04h2.14v7.92z" />
              </svg>
              네이버로 시작하기
            </button>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="mx-6 mt-4 mb-2 min-h-[44px] rounded-xl border border-gray-200 text-sm font-medium text-gray-600 active:bg-gray-50"
          >
            닫기
          </button>
        </Drawer.Content>
      </Drawer.Portal>
    </Drawer.Root>
  )
}
