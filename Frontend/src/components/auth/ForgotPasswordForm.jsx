import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'

import { authAPI } from '../../services/api'
import Button from '../common/Button'
import Input from '../common/Input'
import OTPInput from './OTPInput'

export default function ForgotPasswordForm() {
  const navigate = useNavigate()
  const [step, setStep] = useState('request')
  const [identifier, setIdentifier] = useState('')
  const [otp, setOtp] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const isEmail = identifier.includes('@')

  const handleRequest = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authAPI.forgotPassword(isEmail ? { email: identifier } : { phone: identifier })
      toast.success('If an account exists, a verification code has been sent.')
      setStep('reset')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authAPI.verifyOtpReset({
        [isEmail ? 'email' : 'phone']: identifier,
        otp,
        new_password: newPassword,
      })
      toast.success('Password reset successful. Please log in.')
      navigate('/login')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Invalid or expired code')
    } finally {
      setLoading(false)
    }
  }

  if (step === 'request') {
    return (
      <form onSubmit={handleRequest} className="space-y-4">
        <Input
          label="Email or phone number"
          required
          value={identifier}
          onChange={(e) => setIdentifier(e.target.value)}
        />
        <Button type="submit" loading={loading} className="w-full">
          Send verification code
        </Button>
      </form>
    )
  }

  return (
    <form onSubmit={handleReset} className="space-y-4">
      <OTPInput value={otp} onChange={setOtp} />
      <Input
        label="New password"
        type="password"
        minLength={8}
        required
        value={newPassword}
        onChange={(e) => setNewPassword(e.target.value)}
      />
      <Button type="submit" loading={loading} className="w-full">
        Reset password
      </Button>
    </form>
  )
}
