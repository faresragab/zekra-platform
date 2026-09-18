from django.db import models

from apps.clients.models import Website
from apps.clients.storage_paths import gallery_photo_path, memory_card_path


class MemoryCard(models.Model):
    """One swipeable photo in the 'Our memories' card stack."""

    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name="memory_cards")
    image = models.ImageField(upload_to=memory_card_path)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"MemoryCard #{self.pk} — {self.website.slug}"


class GalleryPhoto(models.Model):
    """One photo in the gallery grid, with an optional caption."""

    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name="gallery_photos")
    image = models.ImageField(upload_to=gallery_photo_path)
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"GalleryPhoto #{self.pk} — {self.website.slug}"
