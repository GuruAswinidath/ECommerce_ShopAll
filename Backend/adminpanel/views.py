from django.db.models import Q, Sum
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import ROLE_CUSTOMER, ROLE_CHOICES, User
from accounts.permissions import IsAdminOrAbove, IsSuperAdmin
from accounts.serializers import UserSerializer
from discounts.models import Discount
from discounts.serializers import DiscountSerializer
from orders.models import Order, OrderItem
from products.models import Category, Product
from products.utils import generate_unique_slug


class AdminDashboardView(APIView):
    """FR-ADMIN-001 / US-012."""

    permission_classes = [IsAdminOrAbove]

    def get(self, request):
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)

        total_users = User.objects.filter(role=ROLE_CUSTOMER).count()
        total_orders = Order.objects.count()
        total_revenue = Order.objects.aggregate(total=Sum('total_amount'))['total'] or 0
        total_products = Product.objects.filter(is_active=True).count()

        todays_orders_qs = Order.objects.filter(created_at__gte=today_start)
        todays_orders = todays_orders_qs.count()
        todays_revenue = todays_orders_qs.aggregate(total=Sum('total_amount'))['total'] or 0

        top_products = (
            OrderItem.objects.values('product__id', 'product__name')
            .annotate(quantity_sold=Sum('quantity'))
            .order_by('-quantity_sold')[:5]
        )

        category_sales = (
            OrderItem.objects.values('product__category__id', 'product__category__name')
            .annotate(revenue=Sum('total_price'))
            .order_by('-revenue')
        )

        recent_orders = (
            Order.objects.select_related('user').order_by('-created_at')[:10]
        )

        low_stock_alerts = Product.objects.filter(is_active=True, stock__lt=10).values(
            'id', 'name', 'stock',
        )

        return Response({
            'metrics': {
                'total_users': total_users,
                'total_orders': total_orders,
                'total_revenue': total_revenue,
                'total_products': total_products,
                'todays_orders': todays_orders,
                'todays_revenue': todays_revenue,
            },
            'top_products': [
                {
                    'product_id': row['product__id'],
                    'product_name': row['product__name'],
                    'quantity_sold': row['quantity_sold'],
                }
                for row in top_products
            ],
            'category_sales': [
                {
                    'category_id': row['product__category__id'],
                    'category_name': row['product__category__name'],
                    'revenue': row['revenue'],
                }
                for row in category_sales
            ],
            'recent_orders': [
                {
                    'order_number': order.order_number,
                    'customer_name': order.user.full_name,
                    'status': order.status,
                    'total_amount': order.total_amount,
                    'created_at': order.created_at,
                }
                for order in recent_orders
            ],
            'low_stock_alerts': list(low_stock_alerts),
        })


class AdminUserListView(APIView):
    """FR-ADMIN-002 (list) / US-013."""

    permission_classes = [IsAdminOrAbove]

    def get(self, request):
        qs = User.objects.all().order_by('-created_at')

        search = request.query_params.get('search')
        if search:
            qs = qs.filter(Q(full_name__icontains=search) | Q(email__icontains=search))

        role = request.query_params.get('role')
        if role:
            qs = qs.filter(role=role)

        total = qs.count()
        return Response({'total': total, 'users': UserSerializer(qs, many=True).data})


class AdminUserDetailView(APIView):
    """FR-ADMIN-002 (update) — super_admin only."""

    permission_classes = [IsSuperAdmin]

    def patch(self, request, user_id):
        user = User.objects.filter(pk=user_id).first()
        if user is None:
            return Response({'detail': 'User not found'}, status=404)

        valid_roles = {choice[0] for choice in ROLE_CHOICES}
        role = request.data.get('role')
        if role is not None:
            if role not in valid_roles:
                return Response({'detail': 'Invalid role'}, status=400)
            user.role = role

        is_active = request.data.get('is_active')
        if is_active is not None:
            user.is_active = bool(is_active)

        user.save()
        return Response({'message': 'User updated', 'user_id': user.id, 'role': user.role})


class AdminProductListCreateView(APIView):
    """FR-ADMIN-003 / US-014."""

    permission_classes = [IsAdminOrAbove]

    def post(self, request):
        data = request.data
        name = (data.get('name') or '').strip()
        category_id = data.get('category_id')
        price = data.get('price')

        if not name or category_id is None or price is None:
            return Response({'detail': 'name, category_id, and price are required'}, status=400)

        category = Category.objects.filter(pk=category_id).first()
        if category is None:
            return Response({'detail': 'Category not found'}, status=404)

        product = Product.objects.create(
            name=name,
            slug=generate_unique_slug(name),
            description=data.get('description'),
            price=price,
            original_price=data.get('original_price'),
            stock=data.get('stock', 0),
            sku=data.get('sku'),
            unit=data.get('unit'),
            brand=data.get('brand'),
            image_url=data.get('image_url'),
            images=data.get('images', []),
            tags=data.get('tags', []),
            is_featured=bool(data.get('is_featured', False)),
            category=category,
        )
        return Response({'message': 'Product created', 'product_id': product.id}, status=201)


class AdminProductDetailView(APIView):
    """FR-ADMIN-003 (update)."""

    permission_classes = [IsAdminOrAbove]

    def patch(self, request, product_id):
        product = Product.objects.filter(pk=product_id).first()
        if product is None:
            return Response({'detail': 'Product not found'}, status=404)

        editable_fields = [
            'name', 'description', 'price', 'original_price', 'stock', 'sku', 'unit',
            'brand', 'image_url', 'images', 'tags', 'is_active', 'is_featured',
        ]
        for field in editable_fields:
            if field in request.data:
                setattr(product, field, request.data[field])

        if 'category_id' in request.data:
            category = Category.objects.filter(pk=request.data['category_id']).first()
            if category is None:
                return Response({'detail': 'Category not found'}, status=404)
            product.category = category

        product.save()
        return Response({'message': 'Product updated', 'product_id': product.id})


class AdminDiscountListCreateView(APIView):
    """FR-ADMIN-004 / US-014."""

    permission_classes = [IsAdminOrAbove]

    def get(self, request):
        discounts = Discount.objects.all().order_by('-created_at')
        return Response(DiscountSerializer(discounts, many=True).data)

    def post(self, request):
        data = request.data
        code = (data.get('code') or '').strip().upper()
        discount_value = data.get('discount_value')

        if not code or discount_value is None:
            return Response({'detail': 'code and discount_value are required'}, status=400)

        if Discount.objects.filter(code=code).exists():
            return Response({'detail': 'Discount code already exists'}, status=400)

        discount = Discount.objects.create(
            code=code,
            description=data.get('description'),
            discount_type=data.get('discount_type', 'percentage'),
            discount_value=discount_value,
            min_order_value=data.get('min_order_value', 0),
            max_uses=data.get('max_uses'),
            expires_at=data.get('expires_at'),
        )
        return Response({'message': 'Discount created', 'code': discount.code}, status=201)
