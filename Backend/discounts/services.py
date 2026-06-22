from django.utils import timezone

from .models import DISCOUNT_FLAT, DISCOUNT_PERCENTAGE, Discount


class DiscountError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def calculate_discount_amount(discount: Discount, subtotal: float) -> float:
    """LLD §3.4."""
    if discount.discount_type == DISCOUNT_PERCENTAGE:
        return subtotal * (discount.discount_value / 100)
    if discount.discount_type == DISCOUNT_FLAT:
        return min(discount.discount_value, subtotal)
    return 0.0


def validate_discount_code(code: str, order_subtotal: float) -> Discount:
    """LLD §3.4 validation order: exists+active, expiry, max uses, min order."""
    discount = Discount.objects.filter(code=code).first()
    if discount is None or not discount.is_active:
        raise DiscountError('Discount code not found', status_code=404)

    if discount.expires_at and discount.expires_at < timezone.now():
        raise DiscountError('Discount code has expired')

    if discount.max_uses is not None and discount.uses_count >= discount.max_uses:
        raise DiscountError('Discount code usage limit reached')

    if order_subtotal < discount.min_order_value:
        raise DiscountError(f'Minimum order value of Rs.{discount.min_order_value:.2f} required')

    return discount
