from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

ROLE_CUSTOMER = 'customer'
ROLE_MANAGER = 'manager'
ROLE_ADMIN = 'admin'
ROLE_SUPER_ADMIN = 'super_admin'

ROLE_CHOICES = [
    (ROLE_CUSTOMER, 'Customer'),
    (ROLE_MANAGER, 'Manager'),
    (ROLE_ADMIN, 'Admin'),
    (ROLE_SUPER_ADMIN, 'Super Admin'),
]

# Role hierarchy per HLD §5.1: customer < manager < admin < super_admin
ROLE_RANK = {ROLE_CUSTOMER: 0, ROLE_MANAGER: 1, ROLE_ADMIN: 2, ROLE_SUPER_ADMIN: 3}
ADMIN_ROLES = (ROLE_ADMIN, ROLE_MANAGER, ROLE_SUPER_ADMIN)


class UserManager(BaseUserManager):
    def create_user(self, email, full_name, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, full_name=full_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, password=None, **extra_fields):
        extra_fields.setdefault('role', ROLE_SUPER_ADMIN)
        extra_fields.setdefault('is_verified', True)
        return self.create_user(email, full_name, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """LLD §1.1 — users table."""

    full_name = models.CharField(max_length=150)
    email = models.EmailField(max_length=255, unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    avatar_url = models.CharField(max_length=500, null=True, blank=True)
    whatsapp_number = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f'{self.full_name} <{self.email}>'

    def save(self, *args, **kwargs):
        if not self.whatsapp_number and self.phone:
            self.whatsapp_number = self.phone
        super().save(*args, **kwargs)

    @property
    def is_staff(self):
        return self.role in ADMIN_ROLES or self.is_superuser

    def has_role_at_least(self, role):
        return ROLE_RANK.get(self.role, 0) >= ROLE_RANK.get(role, 0)
