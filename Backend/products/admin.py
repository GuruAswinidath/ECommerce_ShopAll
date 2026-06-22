from django.contrib import admin

from .models import Category, Product, ProductView


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'sort_order', 'is_active')
    search_fields = ('name', 'slug')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'stock', 'is_active', 'is_featured')
    search_fields = ('name', 'sku')
    list_filter = ('category', 'is_active', 'is_featured')


@admin.register(ProductView)
class ProductViewAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'viewed_at')
