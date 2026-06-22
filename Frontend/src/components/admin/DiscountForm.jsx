import { useState } from 'react'
import toast from 'react-hot-toast'

import { adminAPI } from '../../services/api'
import Badge from '../common/Badge'
import Button from '../common/Button'
import Input from '../common/Input'

const EMPTY = { code: '', description: '', discount_type: 'percentage', discount_value: '', min_order_value: 0, max_uses: '' }

export default function DiscountForm({ discounts, onCreated }) {
  const [form, setForm] = useState(EMPTY)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await adminAPI.createDiscount({
        ...form,
        discount_value: parseFloat(form.discount_value),
        min_order_value: parseFloat(form.min_order_value) || 0,
        max_uses: form.max_uses ? parseInt(form.max_uses, 10) : null,
      })
      toast.success('Discount code created')
      setForm(EMPTY)
      onCreated?.()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Could not create discount')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="card grid gap-3 p-4 md:grid-cols-2">
        <Input label="Code" required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} />
        <select
          value={form.discount_type}
          onChange={(e) => setForm({ ...form, discount_type: e.target.value })}
          className="input-field"
        >
          <option value="percentage">Percentage</option>
          <option value="flat">Flat</option>
        </select>
        <Input label="Value" type="number" step="0.01" required value={form.discount_value} onChange={(e) => setForm({ ...form, discount_value: e.target.value })} />
        <Input label="Min order value" type="number" step="0.01" value={form.min_order_value} onChange={(e) => setForm({ ...form, min_order_value: e.target.value })} />
        <Input label="Max uses (blank = unlimited)" type="number" value={form.max_uses} onChange={(e) => setForm({ ...form, max_uses: e.target.value })} />
        <Input label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        <Button type="submit" loading={loading} className="md:col-span-2">Create discount code</Button>
      </form>

      <div className="card p-4">
        <h3 className="mb-3 font-semibold text-gray-900">All discount codes</h3>
        <table className="w-full text-left text-sm">
          <thead className="text-gray-400">
            <tr><th className="py-1">Code</th><th>Type</th><th>Value</th><th>Used</th><th>Status</th></tr>
          </thead>
          <tbody>
            {discounts?.map((d) => (
              <tr key={d.id} className="border-t border-gray-100">
                <td className="py-2 font-medium">{d.code}</td>
                <td>{d.discount_type}</td>
                <td>{d.discount_value}</td>
                <td>{d.uses_count}{d.max_uses ? ` / ${d.max_uses}` : ''}</td>
                <td><Badge color={d.is_active ? 'green' : 'red'}>{d.is_active ? 'Active' : 'Inactive'}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
