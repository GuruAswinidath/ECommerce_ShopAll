import Badge from '../components/common/Badge'
import EmptyState from '../components/common/EmptyState'
import Spinner from '../components/common/Spinner'
import { useMyOrders } from '../hooks/useOrders'

const STATUS_COLOR = { confirmed: 'green', placed: 'green', pending: 'yellow', cancelled: 'red' }

export default function OrdersPage() {
  const { data: orders, isLoading } = useMyOrders()

  if (isLoading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>
  if (!orders || orders.length === 0) {
    return <EmptyState title="No orders yet" description="Your placed orders will show up here." />
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold text-gray-900">My Orders</h1>
      {orders.map((order) => (
        <div key={order.id} className="card p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">{order.order_number}</p>
              <p className="text-xs text-gray-500">{new Date(order.created_at).toLocaleString()}</p>
            </div>
            <Badge color={STATUS_COLOR[order.status] || 'gray'}>{order.status}</Badge>
          </div>
          <ul className="mt-3 space-y-1 text-sm text-gray-600">
            {order.items.map((item) => (
              <li key={item.id} className="flex justify-between">
                <span>{item.quantity} x {item.product.name}</span>
                <span>Rs.{item.total_price.toFixed(2)}</span>
              </li>
            ))}
          </ul>
          <div className="mt-3 flex justify-between border-t border-gray-100 pt-2 text-sm font-semibold text-gray-900">
            <span>Total</span>
            <span>Rs.{order.total_amount.toFixed(2)}</span>
          </div>
          {order.whatsapp_sent && <p className="mt-1 text-xs text-green-600">WhatsApp receipt sent</p>}
        </div>
      ))}
    </div>
  )
}
