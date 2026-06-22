import { ShoppingCart } from 'lucide-react'
import { Link } from 'react-router-dom'

import Badge from '../common/Badge'

export default function ProductCard({ product, onAddToCart }) {
  return (
    <div className="card group flex flex-col overflow-hidden">
      <Link to={`/product/${product.id}`} className="block aspect-square bg-gray-100">
        {product.image_url ? (
          <img src={product.image_url} alt={product.name} className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-gray-300">No image</div>
        )}
      </Link>
      <div className="flex flex-1 flex-col gap-1 p-3">
        <Link to={`/product/${product.id}`} className="line-clamp-2 text-sm font-medium text-gray-900 hover:text-brand-600">
          {product.name}
        </Link>
        {product.unit && <span className="text-xs text-gray-500">{product.unit}</span>}
        <div className="mt-1 flex items-center gap-2">
          <span className="text-base font-semibold text-gray-900">Rs.{product.price}</span>
          {product.original_price > product.price && (
            <span className="text-xs text-gray-400 line-through">Rs.{product.original_price}</span>
          )}
          {product.discount_pct > 0 && <Badge color="green">{product.discount_pct}% off</Badge>}
        </div>
        {product.stock === 0 ? (
          <Badge color="red">Out of stock</Badge>
        ) : (
          <button
            onClick={() => onAddToCart?.(product)}
            className="btn-primary mt-2 w-full text-sm"
          >
            <ShoppingCart size={16} /> Add to cart
          </button>
        )}
      </div>
    </div>
  )
}
