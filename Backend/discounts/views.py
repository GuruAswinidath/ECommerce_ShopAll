from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import DiscountError, calculate_discount_amount, validate_discount_code


class DiscountValidateView(APIView):
    """FR-DISC-001 — POST /discounts/validate."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = (request.data.get('code') or '').strip()
        try:
            order_subtotal = float(request.data.get('order_subtotal'))
        except (TypeError, ValueError):
            return Response({'detail': 'order_subtotal is required'}, status=400)

        try:
            discount = validate_discount_code(code, order_subtotal)
        except DiscountError as exc:
            return Response({'detail': exc.message}, status=exc.status_code)

        discount_amount = calculate_discount_amount(discount, order_subtotal)
        return Response({
            'valid': True,
            'discount_type': discount.discount_type,
            'discount_value': discount.discount_value,
            'discount_amount': discount_amount,
            'new_total': order_subtotal - discount_amount,
        })
