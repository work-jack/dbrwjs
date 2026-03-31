import { useRouteError, useNavigate } from 'react-router-dom'

export default function RouteErrorFallback() {
  const error = useRouteError()
  const navigate = useNavigate()

  console.error('Route error:', error)

  return (
    <div className="flex min-h-dvh flex-col items-center justify-center gap-4 px-6">
      <span className="text-4xl">&#x26A0;&#xFE0F;</span>
      <h2 className="text-lg font-bold text-gray-900">
        문제가 발생했습니다
      </h2>
      <p className="text-center text-sm text-gray-500">
        일시적인 오류가 발생했습니다.
        <br />
        다시 시도해 주세요.
      </p>
      <button
        type="button"
        onClick={() => navigate('/', { replace: true })}
        className="min-h-[44px] rounded-xl bg-blue-500 px-6 py-2 text-sm font-semibold text-white active:bg-blue-600"
      >
        홈으로 돌아가기
      </button>
    </div>
  )
}
