from django.conf import settings
from django.db import models

from discounts.models import Discount
from products.models import Product

STATUS_PENDING = 'pending'
STATUS_CONFIRMED = 'confirmed'
STATUS_PLACED = 'placed'
STATUS_CANCELLED = 'cancelled'

STATUS_CHOICES = [
    (STATUS_PENDING, 'Pending'),
    (STATUS_CONFIRMED, 'Confirmed'),
    (STATUS_PLACED, 'Placed'),
    (STATUS_CANCELLED, 'Cancelled'),
]


class Order(models.Model):
    """LLD §1.7."""

    order_number = models.CharField(max_length=50, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    subtotal = models.FloatField()
    discount_amount = models.FloatField(default=0)
    total_amount = models.FloatField()
    discount = models.ForeignKey(Discount, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    discount_code = models.CharField(max_length=50, null=True, blank=True)
    delivery_address = models.JSONField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    whatsapp_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number


class OrderItem(models.Model):
    """LLD §1.8."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='order_items')
    quantity = models.IntegerField()
    unit_price = models.FloatField()
    total_price = models.FloatField()

    class Meta:
        db_table = 'order_items'
