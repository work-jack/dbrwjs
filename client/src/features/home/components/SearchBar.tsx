import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useSearchStore } from '@/stores/searchStore'

export default function SearchBar() {
  const [value, setValue] = useState('')
  const navigate = useNavigate()
  const setQuery = useSearchStore((s) => s.setQuery)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const trimmed = value.trim()
    if (trimmed) {
      setQuery(trimmed)
      navigate(`/search?q=${encodeURIComponent(trimmed)}`)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="px-4">
      <div className="relative">
        {/* Magnifying glass icon */}
        <svg
          className="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          strokeWidth={2}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
          />
        </svg>

        <input
          type="search"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="학원, 과외, 스터디 검색"
          className="h-[44px] w-full rounded-xl bg-gray-100 pl-11 pr-4 text-base text-gray-900 placeholder:text-gray-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
        />
      </div>
    </form>
  )
}
