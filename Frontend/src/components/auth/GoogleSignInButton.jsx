import { LogIn } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'

import { authAPI } from '../../services/api'
import { useAuthStore } from '../../context/store'

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID

export default function GoogleSignInButton() {
  const buttonRef = useRef(null)
  const navigate = useNavigate()
  const login = useAuthStore((s) => s.login)
  const [rendered, setRendered] = useState(false)

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID) return

    const handleCredential = async (response) => {
      try {
        const data = await authAPI.google(response.credential)
        login(data.user, data.access_token, data.refresh_token)
        toast.success(`Welcome, ${data.user.full_name}!`)
        navigate('/')
      } catch (error) {
        toast.error(error.response?.data?.detail || 'Google sign-in failed')
      }
    }

    const init = () => {
      if (!window.google?.accounts?.id || !buttonRef.current) return
      window.google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: handleCredential,
      })
      window.google.accounts.id.renderButton(buttonRef.current, {
        theme: 'outline',
        size: 'large',
        width: 320,
      })
      setRendered(true)
    }

    if (window.google?.accounts?.id) {
      init()
    } else {
      const interval = setInterval(() => {
        if (window.google?.accounts?.id) {
          clearInterval(interval)
          init()
        }
      }, 200)
      return () => clearInterval(interval)
    }
  }, [login, navigate])

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="flex w-full items-center gap-2 text-xs uppercase text-gray-400">
        <div className="h-px flex-1 bg-gray-200" />
        or
        <div className="h-px flex-1 bg-gray-200" />
      </div>

      {GOOGLE_CLIENT_ID ? (
        <div ref={buttonRef} />
      ) : (
        <button
          type="button"
          disabled
          title="Set GOOGLE_CLIENT_ID (backend) and VITE_GOOGLE_CLIENT_ID (frontend) in your .env files to enable this — see help.txt §3"
          className="flex w-full max-w-[320px] cursor-not-allowed items-center justify-center gap-2 rounded-md border border-gray-300 bg-gray-50 px-4 py-2 text-sm font-medium text-gray-400"
        >
          <LogIn size={18} />
          Sign in with Google (not configured)
        </button>
      )}

      {GOOGLE_CLIENT_ID && !rendered && (
        <p className="text-xs text-gray-400">Loading Google Sign-In…</p>
      )}
    </div>
  )
}
