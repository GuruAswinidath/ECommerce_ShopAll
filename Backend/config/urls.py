from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/products/', include('products.urls')),
    path('api/v1/categories/', include('products.category_urls')),
    path('api/v1/cart/', include('cart.urls')),
    path('api/v1/orders/', include('orders.urls')),
    path('api/v1/discounts/', include('discounts.urls')),
    path('api/v1/ai/', include('ai_assistant.urls')),
    path('api/v1/whatsapp/', include('integrations.urls')),
    path('api/v1/admin/', include('adminpanel.urls')),
    path('api/v1/health/', include('config.health_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
