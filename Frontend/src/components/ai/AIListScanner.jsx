import { ScanLine, Upload } from 'lucide-react'
import { useState } from 'react'
import toast from 'react-hot-toast'

import { aiAPI, cartAPI } from '../../services/api'
import Badge from '../common/Badge'
import Button from '../common/Button'
import Spinner from '../common/Spinner'

const CONFIDENCE_COLOR = { high: 'green', medium: 'yellow', low: 'red' }

export default function AIListScanner({ onCartUpdated }) {
  const [file, setFile] = useState(null)
  const [scanning, setScanning] = useState(false)
  const [result, setResult] = useState(null)
  const [adding, setAdding] = useState(false)

  const handleScan = async () => {
    if (!file) return
    setScanning(true)
    try {
      const data = await aiAPI.scanOrderList(file)
      setResult(data)
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Could not scan document')
    } finally {
      setScanning(false)
    }
  }

  const handleAddAll = async () => {
    if (!result?.matched_products?.length) return
    setAdding(true)
    try {
      await Promise.all(
        result.matched_products.map((m) =>
          cartAPI.add({ product_id: m.product_id, quantity: m.quantity || 1 }),
        ),
      )
      toast.success('Matched items added to cart')
      onCartUpdated?.()
    } catch {
      toast.error('Some items could not be added')
    } finally {
      setAdding(false)
    }
  }

  return (
    <div className="card p-4">
      <div className="mb-3 flex items-center gap-2 text-gray-900">
        <ScanLine size={20} className="text-brand-500" />
        <h3 className="font-semibold">Scan your shopping list</h3>
      </div>
      <p className="mb-3 text-sm text-gray-500">
        Upload a photo or PDF of a printed shopping list (max 10 MB) and we'll match it to our catalog.
      </p>
      <div className="flex items-center gap-2">
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp,application/pdf"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="text-sm"
        />
        <Button variant="outline" onClick={handleScan} loading={scanning} disabled={!file}>
          <Upload size={16} /> Scan
        </Button>
      </div>

      {scanning && <div className="mt-4 flex items-center gap-2 text-sm text-gray-500"><Spinner size={18} /> Reading your list…</div>}

      {result && (
        <div className="mt-4 space-y-3">
          <p className="text-sm font-medium text-gray-700">{result.message}</p>

          {result.matched_products.length > 0 && (
            <div className="space-y-2">
              {result.matched_products.map((m, i) => (
                <div key={i} className="flex items-center justify-between rounded border border-gray-100 px-3 py-2 text-sm">
                  <div>
                    <p className="font-medium text-gray-800">{m.product_name}</p>
                    <p className="text-xs text-gray-500">matched from &quot;{m.item}&quot;</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span>Rs.{m.price}</span>
                    <Badge color={CONFIDENCE_COLOR[m.confidence] || 'gray'}>{m.confidence}</Badge>
                  </div>
                </div>
              ))}
              <Button onClick={handleAddAll} loading={adding} className="w-full">
                Add all matched items to cart
              </Button>
            </div>
          )}

          {result.unmatched_items.length > 0 && (
            <div>
              <p className="mb-1 text-xs font-medium uppercase text-gray-400">Not found — search manually</p>
              <ul className="list-disc pl-5 text-sm text-gray-600">
                {result.unmatched_items.map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
