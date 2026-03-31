import { Component } from 'react'
import type { ErrorInfo, ReactNode } from 'react'

interface Props {
  children: ReactNode
}

interface State {
  hasError: boolean
}

export default class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError(): State {
    return { hasError: true }
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('ErrorBoundary caught:', error, errorInfo)
  }

  handleRetry = () => {
    this.setState({ hasError: false })
  }

  render() {
    if (this.state.hasError) {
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
            onClick={this.handleRetry}
            className="min-h-[44px] rounded-xl bg-blue-500 px-6 py-2 text-sm font-semibold text-white active:bg-blue-600"
          >
            다시 시도
          </button>
        </div>
      )
    }

    return this.props.children
  }
}
