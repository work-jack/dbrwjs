import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAdminAuthStore } from '@/stores/adminAuthStore'

const adminLinks = [
  { to: '/admin', label: '대시보드', end: true },
  { to: '/admin/academies', label: '교육기관' },
  { to: '/admin/reviews', label: '리뷰관리' },
  { to: '/admin/requests', label: '업체요청' },
  { to: '/admin/owner-claims', label: '원장인증' },
]

export default function AdminLayout() {
  const adminLogout = useAdminAuthStore((s) => s.adminLogout)
  const navigate = useNavigate()

  const handleLogout = () => {
    adminLogout()
    navigate('/admin/login')
  }

  return (
    <div className="min-h-dvh bg-gray-50">
      <header className="sticky top-0 z-40 border-b border-gray-200 bg-white">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4">
          <span className="text-lg font-bold text-gray-900">육전 관리자</span>
          <div className="flex items-center gap-4">
            <nav className="flex gap-4">
              {adminLinks.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  end={link.end}
                  className={({ isActive }) =>
                    `text-sm ${isActive ? 'text-blue-600 font-semibold' : 'text-gray-600 hover:text-gray-900'}`
                  }
                >
                  {link.label}
                </NavLink>
              ))}
            </nav>
            <button
              onClick={handleLogout}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              로그아웃
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl p-4">
        <Outlet />
      </main>
    </div>
  )
}
