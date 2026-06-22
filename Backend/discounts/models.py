from django.db import models

DISCOUNT_PERCENTAGE = 'percentage'
DISCOUNT_FLAT = 'flat'

DISCOUNT_TYPE_CHOICES = [
    (DISCOUNT_PERCENTAGE, 'Percentage'),
    (DISCOUNT_FLAT, 'Flat'),
]


class Discount(models.Model):
    """LLD §1.6."""

    code = models.CharField(max_length=50, unique=True, db_index=True)
    description = models.CharField(max_length=255, null=True, blank=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default=DISCOUNT_PERCENTAGE)
    discount_value = models.FloatField()
    min_order_value = models.FloatField(default=0)
    max_uses = models.IntegerField(null=True, blank=True)
    uses_count = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'discounts'

    def __str__(self):
        return self.code
