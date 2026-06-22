from django.urls import path

from .views import CartAddView, CartItemDetailView, CartView

urlpatterns = [
    path('', CartView.as_view(), name='cart'),
    path('add', CartAddView.as_view(), name='cart-add'),
    path('<int:item_id>', CartItemDetailView.as_view(), name='cart-item-detail'),
]
