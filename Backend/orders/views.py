import logging

from django.db import transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from cart.models import CartItem
from discounts.services import DiscountError, calculate_discount_amount, validate_discount_code
from integrations.whatsapp import build_order_receipt_message, send_whatsapp_message

from .models import Order, OrderItem
from .serializers import OrderSerializer
from .utils import generate_order_number

logger = logging.getLogger(__name__)


class PlaceOrderView(APIView):
    """FR-ORD-001 / US-009."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        cart_items = list(CartItem.objects.filter(user=user).select_related('product'))
        if not cart_items:
            return Response({'detail': 'Cart is empty'}, status=400)

        for item in cart_items:
            if item.product.stock < item.quantity:
                return Response({'detail': f'Insufficient stock for {item.product.name}'}, status=400)

        subtotal = sum(item.product.price * item.quantity for item in cart_items)

        discount = None
        discount_amount = 0.0
        discount_code = (request.data.get('discount_code') or '').strip()
        if discount_code:
            try:
                discount = validate_discount_code(discount_code, subtotal)
            except DiscountError as exc:
                return Response({'detail': exc.message}, status=exc.status_code)
            discount_amount = calculate_discount_amount(discount, subtotal)

        total_amount = subtotal - discount_amount

        with transaction.atomic():
            order = Order.objects.create(
                order_number=generate_order_number(),
                user=user,
                subtotal=subtotal,
                discount_amount=discount_amount,
                total_amount=total_amount,
                discount=discount,
                discount_code=discount.code if discount else None,
                delivery_address=request.data.get('delivery_address'),
                notes=request.data.get('notes'),
            )

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    unit_price=item.product.price,
                    total_price=item.product.price * item.quantity,
                )
                item.product.stock -= item.quantity
                item.product.save(update_fields=['stock'])

            if discount:
                discount.uses_count += 1
                discount.save(update_fields=['uses_count'])

            CartItem.objects.filter(user=user).delete()

        # WhatsApp receipt — non-blocking; failure never aborts the order (RA-003).
        whatsapp_sent = False
        try:
            phone = user.whatsapp_number or user.phone
            if phone:
                whatsapp_sent = send_whatsapp_message(phone, build_order_receipt_message(order))
        except Exception:
            logger.exception('WhatsApp receipt failed for order %s', order.order_number)

        order.whatsapp_sent = whatsapp_sent
        order.save(update_fields=['whatsapp_sent'])

        return Response({
            'order_number': order.order_number,
            'subtotal': order.subtotal,
            'discount_amount': order.discount_amount,
            'total_amount': order.total_amount,
            'status': order.status,
            'whatsapp_sent': order.whatsapp_sent,
        })


class MyOrdersView(APIView):
    """FR-ORD-002."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).prefetch_related('items', 'items__product')
        return Response(OrderSerializer(orders, many=True).data)
