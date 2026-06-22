from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'image_url', 'sort_order']


class ProductListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    discount_pct = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'price', 'original_price', 'discount_pct',
            'stock', 'unit', 'image_url', 'category',
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    discount_pct = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 'original_price', 'discount_pct',
            'stock', 'sku', 'unit', 'brand', 'image_url', 'images', 'tags',
            'is_featured', 'category', 'created_at',
        ]
