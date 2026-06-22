from django.urls import path

from .views import (
    ProductDetailView,
    ProductHomepageView,
    ProductListView,
    ProductRecommendationsView,
)

urlpatterns = [
    path('', ProductListView.as_view(), name='product-list'),
    path('homepage', ProductHomepageView.as_view(), name='product-homepage'),
    path('recommendations', ProductRecommendationsView.as_view(), name='product-recommendations'),
    path('<int:pk>', ProductDetailView.as_view(), name='product-detail'),
]
