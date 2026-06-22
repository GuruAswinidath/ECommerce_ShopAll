import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'

import DashboardMetrics from '../components/admin/DashboardMetrics'
import DiscountForm from '../components/admin/DiscountForm'
import ProductForm from '../components/admin/ProductForm'
import UserTable from '../components/admin/UserTable'
import Spinner from '../components/common/Spinner'
import { adminAPI, productsAPI } from '../services/api'

const TABS = ['Overview', 'Users', 'Products', 'Discounts']

export default function AdminDashboardPage() {
  const [tab, setTab] = useState('Overview')
  const queryClient = useQueryClient()

  const dashboardQuery = useQuery({ queryKey: ['admin-dashboard'], queryFn: adminAPI.dashboard, enabled: tab === 'Overview' })
  const usersQuery = useQuery({ queryKey: ['admin-users'], queryFn: () => adminAPI.users(), enabled: tab === 'Users' })
  const categoriesQuery = useQuery({ queryKey: ['categories'], queryFn: productsAPI.categories, enabled: tab === 'Products' })
  const discountsQuery = useQuery({ queryKey: ['admin-discounts'], queryFn: adminAPI.listDiscounts, enabled: tab === 'Discounts' })

  return (
    <div>
      <h1 className="mb-4 text-xl font-semibold text-gray-900">Admin Dashboard</h1>
      <div className="mb-6 flex gap-2 border-b border-gray-200">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium ${
              tab === t ? 'border-b-2 border-brand-500 text-brand-600' : 'text-gray-500'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === 'Overview' && (
        dashboardQuery.isLoading ? <Spinner /> : <DashboardMetrics data={dashboardQuery.data} />
      )}

      {tab === 'Users' && (
        usersQuery.isLoading ? <Spinner /> : (
          <UserTable
            users={usersQuery.data?.users || []}
            onChanged={() => queryClient.invalidateQueries({ queryKey: ['admin-users'] })}
          />
        )
      )}

      {tab === 'Products' && (
        <ProductForm categories={categoriesQuery.data} onCreated={() => {}} />
      )}

      {tab === 'Discounts' && (
        discountsQuery.isLoading ? <Spinner /> : (
          <DiscountForm
            discounts={discountsQuery.data}
            onCreated={() => queryClient.invalidateQueries({ queryKey: ['admin-discounts'] })}
          />
        )
      )}
    </div>
  )
}
