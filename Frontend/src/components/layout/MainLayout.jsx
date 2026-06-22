import { LayoutDashboard, LogOut, Package, Search, ShoppingCart, User } from 'lucide-react'
import { useState } from 'react'
import { Link, Outlet, useNavigate } from 'react-router-dom'

import AIChatWidget from '../ai/AIChatWidget'
import { useAuthStore, useCartStore } from '../../context/store'

export default function MainLayout() {
  const navigate = useNavigate()
  const { user, logout, isAuthenticated, isAdmin } = useAuthStore()
  const itemCount = useCartStore((s) => s.itemCount)
  const [search, setSearch] = useState('')

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const handleSearch = (e) => {
    e.preventDefault()
    if (search.trim()) navigate(`/search?q=${encodeURIComponent(search.trim())}`)
  }

  return (
    <div className="flex min-h-screen flex-col bg-gray-50">
      <header className="border-b border-gray-200 bg-white">
        <nav className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <Link to="/" className="text-xl font-bold text-brand-600">🛒 ShopAll</Link>
          <form onSubmit={handleSearch} className="hidden flex-1 max-w-md items-center gap-1 md:flex">
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search products…"
              className="input-field"
            />
            <button type="submit" className="btn-outline px-2"><Search size={16} /></button>
          </form>
          <div className="flex items-center gap-4">
            <Link to="/orders" className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900">
              <Package size={18} /> Orders
            </Link>
            <Link to="/cart" className="relative flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900">
              <ShoppingCart size={18} /> Cart
              {itemCount > 0 && (
                <span className="absolute -right-3 -top-2 flex h-5 w-5 items-center justify-center rounded-full bg-brand-500 text-xs text-white">
                  {itemCount}
                </span>
              )}
            </Link>
            {isAdmin() && (
              <Link to="/admin" className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900">
                <LayoutDashboard size={18} /> Admin
              </Link>
            )}
            {isAuthenticated() ? (
              <div className="flex items-center gap-3">
                <span className="flex items-center gap-1 text-sm text-gray-600"><User size={18} /> {user?.full_name}</span>
                <button onClick={handleLogout} className="text-gray-400 hover:text-red-600" aria-label="Log out">
                  <LogOut size={18} />
                </button>
              </div>
            ) : (
              <Link to="/login" className="btn-primary text-sm">Log in</Link>
            )}
          </div>
        </nav>
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">
        <Outlet />
      </main>

      <footer className="border-t border-gray-200 bg-white py-6 text-center text-sm text-gray-400">
        © {new Date().getFullYear()} ShopAll — All-in-One E-Commerce Platform
      </footer>

      {isAuthenticated() && <AIChatWidget />}
    </div>
  )
}
