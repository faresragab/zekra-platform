from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """
    Extends Django's built-in UserAdmin to show/edit our extra `role` field.
    Only Platform Admins (is_staff=True) can ever reach this screen.
    """

    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Platform role", {"fields": ("role",)}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
