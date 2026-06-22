import { Sparkles } from 'lucide-react'
import toast from 'react-hot-toast'

import AIListScanner from '../components/ai/AIListScanner'
import CategoryGrid from '../components/products/CategoryGrid'
import ProductGrid from '../components/products/ProductGrid'
import Spinner from '../components/common/Spinner'
import { useHomepage, useRecommendations } from '../hooks/useProducts'
import { useCart } from '../hooks/useCart'
import { useAuthStore } from '../context/store'

export default function HomePage() {
  const { data, isLoading } = useHomepage()
  const { data: recommendations } = useRecommendations()
  const { addToCart, cartQuery } = useCart()
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated())

  const handleAddToCart = (product) => {
    if (!isAuthenticated) {
      toast.error('Please log in to add items to your cart')
      return
    }
    addToCart.mutate({ product_id: product.id, quantity: 1 })
  }

  if (isLoading) {
    return <div className="flex justify-center py-20"><Spinner size={32} /></div>
  }

  return (
    <div className="space-y-10">
      <section>
        <h2 className="mb-3 text-lg font-semibold text-gray-900">Shop by category</h2>
        <CategoryGrid categories={data?.categories} />
      </section>

      {isAuthenticated && (data?.recently_viewed?.length > 0 || data?.previous_order_items?.length > 0) && (
        <>
          {data.recently_viewed.length > 0 && (
            <section>
              <h2 className="mb-3 text-lg font-semibold text-gray-900">Recently viewed</h2>
              <ProductGrid products={data.recently_viewed} onAddToCart={handleAddToCart} />
            </section>
          )}
          {data.previous_order_items.length > 0 && (
            <section>
              <h2 className="mb-3 text-lg font-semibold text-gray-900">Buy again</h2>
              <ProductGrid products={data.previous_order_items} onAddToCart={handleAddToCart} />
            </section>
          )}
        </>
      )}

      {recommendations?.products?.length > 0 && (
        <section>
          <h2 className="mb-3 flex items-center gap-2 text-lg font-semibold text-gray-900">
            <Sparkles size={18} className="text-brand-500" />
            {recommendations.strategy === 'personalized' ? 'Recommended for you' : 'Trending now'}
          </h2>
          <ProductGrid products={recommendations.products} onAddToCart={handleAddToCart} />
        </section>
      )}

      {isAuthenticated && (
        <section>
          <AIListScanner onCartUpdated={() => cartQuery.refetch()} />
        </section>
      )}

      <section>
        <h2 className="mb-3 text-lg font-semibold text-gray-900">Featured products</h2>
        <ProductGrid products={data?.featured_products} onAddToCart={handleAddToCart} />
      </section>
    </div>
  )
}
