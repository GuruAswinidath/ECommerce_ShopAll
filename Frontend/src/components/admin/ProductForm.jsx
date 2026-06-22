import { useState } from 'react'
import toast from 'react-hot-toast'

import { adminAPI } from '../../services/api'
import Button from '../common/Button'
import Input from '../common/Input'

const EMPTY = {
  name: '', description: '', price: '', original_price: '', stock: 0, sku: '',
  unit: '', brand: '', image_url: '', category_id: '', is_featured: false,
}

export default function ProductForm({ categories, onCreated }) {
  const [form, setForm] = useState(EMPTY)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await adminAPI.createProduct({
        ...form,
        price: parseFloat(form.price),
        original_price: form.original_price ? parseFloat(form.original_price) : null,
        stock: parseInt(form.stock, 10) || 0,
        category_id: parseInt(form.category_id, 10),
        tags: [],
        images: [],
      })
      toast.success('Product created')
      setForm(EMPTY)
      onCreated?.()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Could not create product')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="card grid gap-3 p-4 md:grid-cols-2">
      <Input label="Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
      <select
        required
        value={form.category_id}
        onChange={(e) => setForm({ ...form, category_id: e.target.value })}
        className="input-field"
      >
        <option value="">Select category</option>
        {categories?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
      </select>
      <Input label="Price" type="number" step="0.01" required value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} />
      <Input label="Original price" type="number" step="0.01" value={form.original_price} onChange={(e) => setForm({ ...form, original_price: e.target.value })} />
      <Input label="Stock" type="number" value={form.stock} onChange={(e) => setForm({ ...form, stock: e.target.value })} />
      <Input label="Unit (kg, piece...)" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} />
      <Input label="Brand" value={form.brand} onChange={(e) => setForm({ ...form, brand: e.target.value })} />
      <Input label="SKU" value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} />
      <Input label="Image URL" className="md:col-span-2" value={form.image_url} onChange={(e) => setForm({ ...form, image_url: e.target.value })} />
      <label className="flex items-center gap-2 text-sm md:col-span-2">
        <input type="checkbox" checked={form.is_featured} onChange={(e) => setForm({ ...form, is_featured: e.target.checked })} />
        Featured on homepage
      </label>
      <Button type="submit" loading={loading} className="md:col-span-2">Create product</Button>
    </form>
  )
}
