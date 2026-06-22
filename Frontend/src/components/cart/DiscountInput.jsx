import { useState } from 'react'
import toast from 'react-hot-toast'

import { discountsAPI } from '../../services/api'
import Button from '../common/Button'
import Input from '../common/Input'

export default function DiscountInput({ subtotal, onApplied }) {
  const [code, setCode] = useState('')
  const [loading, setLoading] = useState(false)

  const handleApply = async () => {
    if (!code.trim()) return
    setLoading(true)
    try {
      const result = await discountsAPI.validate({ code: code.trim(), order_subtotal: subtotal })
      onApplied({ ...result, code: code.trim() })
      toast.success(`Discount applied: -Rs.${result.discount_amount.toFixed(2)}`)
    } catch (error) {
      onApplied(null)
      toast.error(error.response?.data?.detail || 'Invalid discount code')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex items-end gap-2">
      <div className="flex-1">
        <Input
          label="Promo code"
          placeholder="e.g. WELCOME10"
          value={code}
          onChange={(e) => setCode(e.target.value.toUpperCase())}
        />
      </div>
      <Button variant="outline" loading={loading} onClick={handleApply}>
        Apply
      </Button>
    </div>
  )
}
