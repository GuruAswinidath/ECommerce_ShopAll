from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'role', 'is_active', 'is_verified', 'created_at')
    search_fields = ('full_name', 'email', 'phone')
    list_filter = ('role', 'is_active', 'is_verified')
