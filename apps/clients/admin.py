from django.contrib import admin

from .models import Client, Website, WebsiteSettings


class WebsiteSettingsInline(admin.StackedInline):
    model = WebsiteSettings
    extra = 0
    # The password field is never shown/edited as plain text here.
    exclude = ("site_password_hash",)
    readonly_fields = ("updated_at",)


class WebsiteInline(admin.TabularInline):
    model = Website
    extra = 0
    fields = ("slug", "is_active", "created_at")
    readonly_fields = ("created_at",)
    show_change_link = True


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("display_name", "user", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("display_name", "user__username", "user__email")
    inlines = [WebsiteInline]


@admin.register(Website)
class WebsiteAdmin(admin.ModelAdmin):
    list_display = ("slug", "client", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("slug", "client__display_name")
    inlines = [WebsiteSettingsInline]
