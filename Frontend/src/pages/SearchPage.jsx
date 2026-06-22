import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import toast from 'react-hot-toast'

import ProductGrid from '../components/products/ProductGrid'
import Spinner from '../components/common/Spinner'
import { useProductList } from '../hooks/useProducts'
import { useCart } from '../hooks/useCart'
import { useAuthStore } from '../context/store'

const PER_PAGE = 20

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const query = searchParams.get('q') || ''
  const [page, setPage] = useState(1)

  const { data, isLoading } = useProductList({ search: query, page, per_page: PER_PAGE })
  const { addToCart } = useCart()
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated())

  const handleAddToCart = (product) => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to your cart')
      return
    }
    addToCart.mutate({ product_id: product.id, quantity: 1 })
  }

  const totalPages = data ? Math.ceil(data.total / PER_PAGE) : 1

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold text-gray-900">Search results for &quot;{query}&quot;</h1>
      {isLoading ? (
        <div className="flex justify-center py-20"><Spinner size={32} /></div>
      ) : (
        <>
          <ProductGrid products={data?.products} onAddToCart={handleAddToCart} emptyMessage="No matching products" />
          {totalPages > 1 && (
            <div className="mt-6 flex justify-center gap-2">
              {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
                <button
                  key={p}
                  onClick={() => setPage(p)}
                  className={`rounded px-3 py-1 text-sm ${p === page ? 'bg-brand-500 text-white' : 'bg-gray-100 text-gray-600'}`}
                >
                  {p}
                </button>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}
