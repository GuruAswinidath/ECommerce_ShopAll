from django.db.models import Q
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Product, ProductView
from .recommendations import get_recommendations_for_user
from .serializers import CategorySerializer, ProductDetailSerializer, ProductListSerializer


class ProductListView(APIView):
    """FR-PROD-001 — GET /products/."""

    permission_classes = [AllowAny]

    def get(self, request):
        qs = Product.objects.filter(is_active=True)

        category_id = request.query_params.get('category_id')
        if category_id:
            qs = qs.filter(category_id=category_id)

        search = request.query_params.get('search')
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(tags__icontains=search))

        featured = request.query_params.get('featured')
        if featured is not None:
            qs = qs.filter(is_featured=featured.lower() in ('true', '1', 'yes'))

        try:
            page = max(int(request.query_params.get('page', 1)), 1)
        except ValueError:
            page = 1
        try:
            per_page = min(max(int(request.query_params.get('per_page', 20)), 1), 100)
        except ValueError:
            per_page = 20

        total = qs.count()
        start = (page - 1) * per_page
        products = qs[start:start + per_page]

        return Response({
            'total': total,
            'page': page,
            'per_page': per_page,
            'products': ProductListSerializer(products, many=True).data,
        })


class ProductHomepageView(APIView):
    """FR-PROD-002 — GET /products/homepage."""

    permission_classes = [AllowAny]

    def get(self, request):
        featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
        categories = Category.objects.filter(is_active=True).order_by('sort_order')

        recently_viewed = []
        previous_order_items = []
        is_returning_user = False

        user = request.user
        if user and user.is_authenticated:
            # LLD §3.9
            recently_viewed = [
                v.product for v in
                ProductView.objects.filter(user=user, product__is_active=True)
                .select_related('product').order_by('-viewed_at')[:8]
            ]

            # LLD §3.10 — lazy import avoids a circular import with orders.models
            from orders.models import Order, OrderItem

            last_order_ids = list(
                Order.objects.filter(user=user).order_by('-created_at').values_list('id', flat=True)[:2]
            )
            seen_ids = set()
            if last_order_ids:
                for item in (
                    OrderItem.objects.filter(order_id__in=last_order_ids, product__is_active=True)
                    .select_related('product').order_by('-order__created_at')
                ):
                    if item.product_id not in seen_ids:
                        seen_ids.add(item.product_id)
                        previous_order_items.append(item.product)
                    if len(previous_order_items) >= 8:
                        break

            is_returning_user = bool(recently_viewed or previous_order_items)

        return Response({
            'featured_products': ProductListSerializer(featured_products, many=True).data,
            'categories': CategorySerializer(categories, many=True).data,
            'recently_viewed': ProductListSerializer(recently_viewed, many=True).data,
            'previous_order_items': ProductListSerializer(previous_order_items, many=True).data,
            'is_returning_user': is_returning_user,
        })


class ProductDetailView(APIView):
    """FR-PROD-003 — GET /products/{id}."""

    permission_classes = [AllowAny]

    def get(self, request, pk):
        product = Product.objects.filter(pk=pk, is_active=True).select_related('category').first()
        if product is None:
            return Response({'detail': 'Product not found'}, status=404)

        user = request.user
        if user and user.is_authenticated:
            ProductView.objects.update_or_create(user=user, product=product)

        return Response(ProductDetailSerializer(product).data)


class ProductRecommendationsView(APIView):
    """Auto-recommendation system — GET /products/recommendations.

    Personalized for authenticated users with order/view history (category
    affinity ranked by popularity); falls back to a trending list otherwise.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        products, strategy = get_recommendations_for_user(request.user)
        return Response({
            'strategy': strategy,
            'products': ProductListSerializer(products, many=True).data,
        })


class CategoryListView(APIView):
    """FR-PROD-004 — GET /categories/."""

    permission_classes = [AllowAny]

    def get(self, request):
        categories = Category.objects.filter(is_active=True).order_by('sort_order')
        return Response(CategorySerializer(categories, many=True).data)
