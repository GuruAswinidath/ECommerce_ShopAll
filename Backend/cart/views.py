from django.db.models import Sum
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product

from .models import CartItem
from .serializers import CartItemSerializer


class CartView(APIView):
    """FR-CART-001 / FR-CART-004 (clear)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = CartItem.objects.filter(user=request.user).select_related('product', 'product__category')
        subtotal = sum(item.item_total for item in items)
        item_count = sum(item.quantity for item in items)
        return Response({
            'items': CartItemSerializer(items, many=True).data,
            'subtotal': subtotal,
            'item_count': item_count,
        })

    def delete(self, request):
        CartItem.objects.filter(user=request.user).delete()
        return Response({'message': 'Cart cleared'})


class CartAddView(APIView):
    """FR-CART-002."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1) or 1)

        product = Product.objects.filter(pk=product_id, is_active=True).first()
        if product is None:
            return Response({'detail': 'Product not found'}, status=404)

        existing = CartItem.objects.filter(user=request.user, product=product).first()
        desired_quantity = (existing.quantity if existing else 0) + quantity

        if product.stock < desired_quantity:
            return Response({'detail': f'Insufficient stock for {product.name}'}, status=400)

        if existing:
            existing.quantity = desired_quantity
            existing.save(update_fields=['quantity'])
        else:
            CartItem.objects.create(user=request.user, product=product, quantity=quantity)

        return Response({'message': 'Added to cart', 'product_name': product.name})


class CartItemDetailView(APIView):
    """FR-CART-003 / FR-CART-004 (single item)."""

    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        item = CartItem.objects.filter(pk=item_id, user=request.user).select_related('product').first()
        if item is None:
            return Response({'detail': 'Cart item not found'}, status=404)

        quantity = int(request.data.get('quantity', 0) or 0)
        if quantity <= 0:
            item.delete()
            return Response({'message': 'Item removed from cart'})

        if item.product.stock < quantity:
            return Response({'detail': f'Insufficient stock for {item.product.name}'}, status=400)

        item.quantity = quantity
        item.save(update_fields=['quantity'])
        return Response({'message': 'Cart updated'})

    def delete(self, request, item_id):
        deleted, _ = CartItem.objects.filter(pk=item_id, user=request.user).delete()
        if not deleted:
            return Response({'detail': 'Cart item not found'}, status=404)
        return Response({'message': 'Item removed from cart'})
