from django.db import models

from apps.clients.models import Website
from apps.clients.storage_paths import video_path, video_poster_path


class VideoClip(models.Model):
    """The single 'Our film' video for a website, with its poster image."""

    website = models.OneToOneField(Website, on_delete=models.CASCADE, related_name="video_clip")
    video_file = models.FileField(upload_to=video_path)
    poster_image = models.ImageField(upload_to=video_poster_path, blank=True, null=True)

    def __str__(self):
        return f"Video for {self.website.slug}"
