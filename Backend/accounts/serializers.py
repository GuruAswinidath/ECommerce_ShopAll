from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'full_name', 'email', 'phone', 'role', 'is_active',
            'is_verified', 'avatar_url', 'whatsapp_number', 'created_at',
        ]
