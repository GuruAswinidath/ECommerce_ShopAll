import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'

import CartItemRow from '../components/cart/CartItem'
import CartSummary from '../components/cart/CartSummary'
import DiscountInput from '../components/cart/DiscountInput'
import Button from '../components/common/Button'
import EmptyState from '../components/common/EmptyState'
import Spinner from '../components/common/Spinner'
import { useCart } from '../hooks/useCart'
import { usePlaceOrder } from '../hooks/useOrders'

export default function CartPage() {
  const { cartQuery, updateItem, removeItem } = useCart()
  const placeOrder = usePlaceOrder()
  const navigate = useNavigate()
  const [discount, setDiscount] = useState(null)

  const cart = cartQuery.data

  if (cartQuery.isLoading) return <div className="flex justify-center py-20"><Spinner size={32} /></div>

  if (!cart || cart.items.length === 0) {
    return <EmptyState title="Your cart is empty" description="Browse products and add something you like." />
  }

  const discountAmount = discount?.discount_amount || 0
  const total = cart.subtotal - discountAmount

  const handlePlaceOrder = async () => {
    try {
      const order = await placeOrder.mutateAsync({ discount_code: discount?.code })
      toast.success(`Order ${order.order_number} placed!`)
      navigate('/orders')
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Could not place order')
    }
  }

  return (
    <div className="grid gap-8 md:grid-cols-3">
      <div className="card md:col-span-2 p-4">
        <h1 className="mb-4 text-lg font-semibold text-gray-900">Your cart</h1>
        {cart.items.map((item) => (
          <CartItemRow
            key={item.id}
            item={item}
            onUpdateQuantity={(itemId, quantity) => updateItem.mutate({ itemId, quantity })}
            onRemove={(itemId) => removeItem.mutate(itemId)}
          />
        ))}
      </div>
      <div className="card space-y-4 p-4">
        <DiscountInput
          subtotal={cart.subtotal}
          onApplied={setDiscount}
        />
        <CartSummary subtotal={cart.subtotal} discountAmount={discountAmount} total={total} />
        <Button className="w-full" loading={placeOrder.isPending} onClick={handlePlaceOrder}>
          Buy Now
        </Button>
      </div>
    </div>
  )
}
