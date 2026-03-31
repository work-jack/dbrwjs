import { RouterProvider } from 'react-router-dom'
import { router } from '@/routes'
import ToastContainer from '@/shared/components/Toast'

export default function App() {
  return (
    <>
      <RouterProvider router={router} />
      <ToastContainer />
    </>
  )
}
