from django.urls import path

from .views import (
    AdminDashboardView,
    AdminDiscountListCreateView,
    AdminProductDetailView,
    AdminProductListCreateView,
    AdminUserDetailView,
    AdminUserListView,
)

urlpatterns = [
    path('dashboard', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('users', AdminUserListView.as_view(), name='admin-user-list'),
    path('users/<int:user_id>', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('products', AdminProductListCreateView.as_view(), name='admin-product-list-create'),
    path('products/<int:product_id>', AdminProductDetailView.as_view(), name='admin-product-detail'),
    path('discounts', AdminDiscountListCreateView.as_view(), name='admin-discount-list-create'),
]
