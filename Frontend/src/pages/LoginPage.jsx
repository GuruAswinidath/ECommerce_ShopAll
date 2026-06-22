import { Link } from 'react-router-dom'

import GoogleSignInButton from '../components/auth/GoogleSignInButton'
import LoginForm from '../components/auth/LoginForm'

export default function LoginPage() {
  return (
    <div className="mx-auto max-w-sm">
      <h1 className="mb-6 text-center text-2xl font-bold text-gray-900">Log in to ShopAll</h1>
      <LoginForm />
      <div className="mt-4">
        <GoogleSignInButton />
      </div>
      <p className="mt-4 text-center text-sm text-gray-500">
        Forgot your password? <Link to="/forgot-password" className="text-brand-600 hover:underline">Reset it</Link>
      </p>
      <p className="mt-2 text-center text-sm text-gray-500">
        New here? <Link to="/signup" className="text-brand-600 hover:underline">Create an account</Link>
      </p>
    </div>
  )
}
