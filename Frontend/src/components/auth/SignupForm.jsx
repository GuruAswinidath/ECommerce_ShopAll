import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'

import { authAPI } from '../../services/api'
import Button from '../common/Button'
import Input from '../common/Input'

export default function SignupForm() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', email: '', phone: '', password: '' })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authAPI.signup(form)
      toast.success('Account created! Check your email for the verification code.')
      navigate('/login')
    } catch (error) {
      const detail = error.response?.data?.detail
      const fieldErrors = error.response?.data
      toast.error(detail || (fieldErrors ? Object.values(fieldErrors).flat().join(' ') : 'Signup failed'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="Full name"
        required
        value={form.full_name}
        onChange={(e) => setForm({ ...form, full_name: e.target.value })}
      />
      <Input
        label="Email"
        type="email"
        required
        value={form.email}
        onChange={(e) => setForm({ ...form, email: e.target.value })}
      />
      <Input
        label="Phone (used for WhatsApp receipts)"
        value={form.phone}
        onChange={(e) => setForm({ ...form, phone: e.target.value })}
      />
      <Input
        label="Password"
        type="password"
        minLength={8}
        required
        value={form.password}
        onChange={(e) => setForm({ ...form, password: e.target.value })}
      />
      <Button type="submit" loading={loading} className="w-full">
        Create account
      </Button>
    </form>
  )
}
