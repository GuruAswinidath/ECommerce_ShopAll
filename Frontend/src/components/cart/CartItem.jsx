import { Minus, Plus, Trash2 } from 'lucide-react'

export default function CartItem({ item, onUpdateQuantity, onRemove }) {
  return (
    <div className="flex items-center gap-4 border-b border-gray-100 py-4 last:border-0">
      <div className="h-16 w-16 shrink-0 rounded bg-gray-100">
        {item.product.image_url && (
          <img src={item.product.image_url} alt={item.product.name} className="h-full w-full rounded object-cover" />
        )}
      </div>
      <div className="flex-1">
        <p className="text-sm font-medium text-gray-900">{item.product.name}</p>
        <p className="text-sm text-gray-500">Rs.{item.product.price} {item.product.unit && `/ ${item.product.unit}`}</p>
      </div>
      <div className="flex items-center gap-2">
        <button onClick={() => onUpdateQuantity(item.id, item.quantity - 1)} className="btn-outline px-2 py-1">
          <Minus size={14} />
        </button>
        <span className="w-8 text-center text-sm">{item.quantity}</span>
        <button onClick={() => onUpdateQuantity(item.id, item.quantity + 1)} className="btn-outline px-2 py-1">
          <Plus size={14} />
        </button>
      </div>
      <p className="w-20 text-right text-sm font-semibold">Rs.{item.item_total.toFixed(2)}</p>
      <button onClick={() => onRemove(item.id)} className="text-gray-400 hover:text-red-600">
        <Trash2 size={18} />
      </button>
    </div>
  )
}
