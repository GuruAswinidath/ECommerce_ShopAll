import EmptyState from '../common/EmptyState'
import ProductCard from './ProductCard'

export default function ProductGrid({ products, onAddToCart, emptyMessage = 'No products found' }) {
  if (!products || products.length === 0) {
    return <EmptyState title={emptyMessage} description="Try a different search or category." />
  }

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
      {products.map((product) => (
        <ProductCard key={product.id} product={product} onAddToCart={onAddToCart} />
      ))}
    </div>
  )
}
