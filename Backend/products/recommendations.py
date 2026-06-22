from collections import Counter

from django.db.models import Count

from .models import Product

RECOMMENDATION_LIMIT = 12


def get_recommendations_for_user(user):
    """Auto-recommendation engine.

    Authenticated users: builds a category-affinity profile from order
    history + recently viewed products, ranks unpurchased products in those
    categories by popularity (units sold), then tops up with global
    best-sellers/featured products if there aren't enough category matches.

    Anonymous users / users with no history: falls back to a simple
    "trending now" list of best-selling and featured products.
    """
    if user is None or not user.is_authenticated:
        return _trending_products(), 'trending'

    # Lazy import avoids a circular import with orders.models (which imports products.models).
    from orders.models import OrderItem

    purchased_product_ids = set(
        OrderItem.objects.filter(order__user=user).values_list('product_id', flat=True)
    )

    category_counter = Counter(
        OrderItem.objects.filter(order__user=user).values_list('product__category_id', flat=True)
    )
    category_counter.update(
        user.product_views.values_list('product__category_id', flat=True)
    )

    if not category_counter:
        return _trending_products(exclude_ids=purchased_product_ids), 'trending'

    recommended = []
    seen_ids = set(purchased_product_ids)

    for category_id, _weight in category_counter.most_common():
        if len(recommended) >= RECOMMENDATION_LIMIT:
            break
        candidates = (
            Product.objects.filter(is_active=True, category_id=category_id, stock__gt=0)
            .exclude(id__in=seen_ids)
            .annotate(units_sold=Count('order_items'))
            .order_by('-units_sold', '-is_featured', '-created_at')
        )
        for product in candidates[: RECOMMENDATION_LIMIT - len(recommended)]:
            recommended.append(product)
            seen_ids.add(product.id)

    if len(recommended) < RECOMMENDATION_LIMIT:
        topup = _trending_products(exclude_ids=seen_ids, limit=RECOMMENDATION_LIMIT - len(recommended))
        recommended.extend(topup)

    return recommended, 'personalized'


def _trending_products(exclude_ids=None, limit=RECOMMENDATION_LIMIT):
    qs = Product.objects.filter(is_active=True, stock__gt=0)
    if exclude_ids:
        qs = qs.exclude(id__in=exclude_ids)
    return list(
        qs.annotate(units_sold=Count('order_items'))
        .order_by('-units_sold', '-is_featured', '-created_at')[:limit]
    )
