from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model for the whole platform.

    We use ONE user model for both Platform Admins and Clients, distinguished
    by `role`. Platform Admins additionally have `is_staff=True` so they can
    use the Django Admin; Clients never get `is_staff`, so they can never log
    into /admin/ even if they guessed the URL.
    """

    class Role(models.TextChoices):
        PLATFORM_ADMIN = "platform_admin", "Platform Admin"
        CLIENT = "client", "Client"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT)

    def is_client(self) -> bool:
        return self.role == self.Role.CLIENT

    def is_platform_admin(self) -> bool:
        return self.role == self.Role.PLATFORM_ADMIN

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
