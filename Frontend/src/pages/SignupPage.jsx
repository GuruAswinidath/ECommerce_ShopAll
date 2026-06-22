import { Link } from 'react-router-dom'

import GoogleSignInButton from '../components/auth/GoogleSignInButton'
import SignupForm from '../components/auth/SignupForm'

export default function SignupPage() {
  return (
    <div className="mx-auto max-w-sm">
      <h1 className="mb-6 text-center text-2xl font-bold text-gray-900">Create your ShopAll account</h1>
      <SignupForm />
      <div className="mt-4">
        <GoogleSignInButton />
      </div>
      <p className="mt-4 text-center text-sm text-gray-500">
        Already have an account? <Link to="/login" className="text-brand-600 hover:underline">Log in</Link>
      </p>
    </div>
  )
}
