export default function CartSummary({ subtotal, discountAmount = 0, total }) {
  return (
    <div className="space-y-2 text-sm">
      <div className="flex justify-between text-gray-600">
        <span>Subtotal</span>
        <span>Rs.{subtotal.toFixed(2)}</span>
      </div>
      {discountAmount > 0 && (
        <div className="flex justify-between text-green-600">
          <span>Discount</span>
          <span>-Rs.{discountAmount.toFixed(2)}</span>
        </div>
      )}
      <div className="flex justify-between border-t border-gray-200 pt-2 text-base font-semibold text-gray-900">
        <span>Total</span>
        <span>Rs.{total.toFixed(2)}</span>
      </div>
    </div>
  )
}
