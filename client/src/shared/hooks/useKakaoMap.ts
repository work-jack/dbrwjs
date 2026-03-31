import { useState, useEffect } from 'react'

const KAKAO_SDK_URL = 'https://dapi.kakao.com/v2/maps/sdk.js'

let loadPromise: Promise<void> | null = null

function loadKakaoSdk(): Promise<void> {
  // 이미 로드 완료된 경우
  if (window.kakao?.maps) {
    return new Promise<void>((resolve) => {
      kakao.maps.load(() => resolve())
    })
  }

  // 진행 중인 로드가 있으면 재사용
  if (loadPromise) return loadPromise

  const apiKey = import.meta.env.VITE_KAKAO_MAP_KEY
  if (!apiKey) {
    return Promise.reject(new Error('카카오맵 API 키가 설정되지 않았습니다.'))
  }

  loadPromise = new Promise<void>((resolve, reject) => {
    // 이전 실패한 스크립트 태그 제거
    const old = document.getElementById('kakao-map-sdk')
    if (old) old.remove()

    const script = document.createElement('script')
    script.id = 'kakao-map-sdk'
    script.src = `${KAKAO_SDK_URL}?appkey=${apiKey}&libraries=services,clusterer&autoload=false`
    script.async = true

    script.onload = () => {
      if (window.kakao?.maps) {
        kakao.maps.load(() => resolve())
      } else {
        loadPromise = null
        reject(new Error('카카오맵 SDK 로드에 실패했습니다'))
      }
    }

    script.onerror = () => {
      loadPromise = null
      script.remove()
      reject(new Error('카카오맵 SDK 로드에 실패했습니다'))
    }

    document.head.appendChild(script)
  })

  return loadPromise
}

export function useKakaoMap() {
  const [isLoaded, setIsLoaded] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setError(null)
    loadKakaoSdk()
      .then(() => setIsLoaded(true))
      .catch((err: Error) => {
        setError(err.message)
        loadPromise = null // 다음 시도 허용
      })
  }, [])

  return { isLoaded, error }
}
