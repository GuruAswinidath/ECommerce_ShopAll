import { Link } from 'react-router-dom'

export default function CategoryGrid({ categories }) {
  if (!categories || categories.length === 0) return null

  return (
    <div className="grid grid-cols-4 gap-3 sm:grid-cols-8">
      {categories.map((category) => (
        <Link
          key={category.id}
          to={`/category/${category.slug}`}
          className="card flex flex-col items-center gap-2 p-3 text-center hover:border-brand-500"
        >
          <span className="text-2xl">{category.icon || '🛒'}</span>
          <span className="text-xs font-medium text-gray-700">{category.name}</span>
        </Link>
      ))}
    </div>
  )
}
