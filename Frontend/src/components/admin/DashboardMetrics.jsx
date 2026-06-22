import Badge from '../common/Badge'

function MetricCard({ label, value }) {
  return (
    <div className="card p-4">
      <p className="text-xs uppercase text-gray-400">{label}</p>
      <p className="mt-1 text-2xl font-semibold text-gray-900">{value}</p>
    </div>
  )
}

export default function DashboardMetrics({ data }) {
  if (!data) return null
  const { metrics, top_products, category_sales, recent_orders, low_stock_alerts } = data

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <MetricCard label="Total Users" value={metrics.total_users} />
        <MetricCard label="Total Orders" value={metrics.total_orders} />
        <MetricCard label="Total Revenue" value={`Rs.${metrics.total_revenue.toFixed(2)}`} />
        <MetricCard label="Active Products" value={metrics.total_products} />
        <MetricCard label="Today's Orders" value={metrics.todays_orders} />
        <MetricCard label="Today's Revenue" value={`Rs.${metrics.todays_revenue.toFixed(2)}`} />
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="card p-4">
          <h3 className="mb-3 font-semibold text-gray-900">Top 5 Products</h3>
          <ul className="space-y-2 text-sm">
            {top_products.map((p) => (
              <li key={p.product_id} className="flex justify-between">
                <span>{p.product_name}</span>
                <span className="font-medium">{p.quantity_sold} sold</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="card p-4">
          <h3 className="mb-3 font-semibold text-gray-900">Category Revenue</h3>
          <ul className="space-y-2 text-sm">
            {category_sales.map((c) => (
              <li key={c.category_id} className="flex justify-between">
                <span>{c.category_name}</span>
                <span className="font-medium">Rs.{c.revenue.toFixed(2)}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="card p-4">
        <h3 className="mb-3 font-semibold text-gray-900">Recent Orders</h3>
        <table className="w-full text-left text-sm">
          <thead className="text-gray-400">
            <tr><th className="py-1">Order #</th><th>Customer</th><th>Status</th><th>Total</th></tr>
          </thead>
          <tbody>
            {recent_orders.map((o) => (
              <tr key={o.order_number} className="border-t border-gray-100">
                <td className="py-2">{o.order_number}</td>
                <td>{o.customer_name}</td>
                <td><Badge color="blue">{o.status}</Badge></td>
                <td>Rs.{o.total_amount.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {low_stock_alerts.length > 0 && (
        <div className="card border-yellow-200 bg-yellow-50 p-4">
          <h3 className="mb-2 font-semibold text-yellow-800">Low Stock Alerts</h3>
          <ul className="text-sm text-yellow-700">
            {low_stock_alerts.map((p) => (
              <li key={p.id}>{p.name} — {p.stock} units left</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
