from django.contrib import admin

from .models import GalleryPhoto, MemoryCard


@admin.register(MemoryCard)
class MemoryCardAdmin(admin.ModelAdmin):
    list_display = ("id", "website", "order")
    list_filter = ("website",)


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
    list_display = ("id", "website", "caption", "order")
    list_filter = ("website",)
