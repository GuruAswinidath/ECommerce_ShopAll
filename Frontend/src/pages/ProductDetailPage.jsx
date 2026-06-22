import { useParams } from 'react-router-dom'
import toast from 'react-hot-toast'

import Badge from '../components/common/Badge'
import Button from '../components/common/Button'
import Spinner from '../components/common/Spinner'
import { useProductDetail } from '../hooks/useProducts'
import { useCart } from '../hooks/useCart'
import { useAuthStore } from '../context/store'

export default function ProductDetailPage() {
  const { id } = useParams()
  const { data: product, isLoading } = useProductDetail(id)
  const { addToCart } = useCart()
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated())

  if (isLoading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>
  if (!product) return <p className="text-center text-gray-500">Product not found</p>

  const handleAddToCart = () => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to your cart')
      return
    }
    addToCart.mutate({ product_id: product.id, quantity: 1 })
  }

  return (
    <div className="grid gap-8 md:grid-cols-2">
      <div className="aspect-square rounded-lg bg-gray-100">
        {product.image_url && <img src={product.image_url} alt={product.name} className="h-full w-full rounded-lg object-cover" />}
      </div>
      <div>
        <Badge color="blue">{product.category?.name}</Badge>
        <h1 className="mt-2 text-2xl font-bold text-gray-900">{product.name}</h1>
        {product.brand && <p className="text-sm text-gray-500">{product.brand}</p>}
        <div className="mt-4 flex items-center gap-3">
          <span className="text-2xl font-semibold text-gray-900">Rs.{product.price}</span>
          {product.original_price > product.price && (
            <span className="text-gray-400 line-through">Rs.{product.original_price}</span>
          )}
          {product.discount_pct > 0 && <Badge color="green">{product.discount_pct}% off</Badge>}
        </div>
        <p className="mt-4 text-sm text-gray-600">{product.description}</p>
        <p className="mt-2 text-sm text-gray-500">
          {product.stock > 0 ? `${product.stock} in stock` : 'Out of stock'}
        </p>
        <Button className="mt-6" disabled={product.stock === 0} onClick={handleAddToCart}>
          Add to cart
        </Button>
      </div>
    </div>
  )
}
