from django.urls import path

from .views import MyOrdersView, PlaceOrderView

urlpatterns = [
    path('place', PlaceOrderView.as_view(), name='order-place'),
    path('my-orders', MyOrdersView.as_view(), name='order-my-orders'),
]
