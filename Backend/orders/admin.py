from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_number', 'user', 'status', 'total_amount', 'whatsapp_sent', 'created_at')
    search_fields = ('order_number', 'user__email')
    list_filter = ('status', 'whatsapp_sent')
    inlines = [OrderItemInline]
