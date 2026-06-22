from django.contrib import admin

from .models import Discount


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = ('id', 'code', 'discount_type', 'discount_value', 'uses_count', 'max_uses', 'is_active', 'expires_at')
    search_fields = ('code',)
