from django.conf import settings
from django.db import models

from products.models import Product


class CartItem(models.Model):
    """LLD §1.5 — one row per user-product pair; add increments quantity."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], name='unique_user_product_cart_item'),
        ]

    @property
    def item_total(self):
        return self.product.price * self.quantity
