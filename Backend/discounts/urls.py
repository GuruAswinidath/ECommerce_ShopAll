from django.urls import path

from .views import DiscountValidateView

urlpatterns = [
    path('validate', DiscountValidateView.as_view(), name='discount-validate'),
]
