from django.urls import path

from .views import ScanOrderListView, SupportChatView

urlpatterns = [
    path('scan-order-list', ScanOrderListView.as_view(), name='ai-scan-order-list'),
    path('support-chat', SupportChatView.as_view(), name='ai-support-chat'),
]
