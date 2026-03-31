import { Outlet } from 'react-router-dom'
import BottomNav from './BottomNav'

export default function MainLayout() {
  return (
    <div className="mx-auto min-h-dvh max-w-[430px] bg-white">
      <main className="pb-[72px]">
        <Outlet />
      </main>
      <BottomNav />
    </div>
  )
}
