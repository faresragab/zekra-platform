from rest_framework import serializers

from apps.clients.models import Website, WebsiteSettings
from apps.media_content.models import VideoClip
from apps.memories.models import GalleryPhoto, MemoryCard


# --- Client dashboard (private, auth required) ------------------------------

class MemoryCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemoryCard
        fields = ["id", "image", "order"]


class GalleryPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryPhoto
        fields = ["id", "image", "caption", "order"]


class WebsiteSettingsSerializer(serializers.ModelSerializer):
    new_password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = WebsiteSettings
        fields = [
            "partner1_name",
            "partner2_name",
            "hero_year_label",
            "story_start_date",
            "beginning_text",
            "letter_text",
            "letter_signature",
            "background_music",
            "new_password",
        ]

    def update(self, instance, validated_data):
        new_password = validated_data.pop("new_password", None)
        instance = super().update(instance, validated_data)
        if new_password:
            instance.set_site_password(new_password)
            instance.save()
        return instance


# --- Public (read-only, no auth) --------------------------------------------

class PublicWebsiteSerializer(serializers.ModelSerializer):
    partner1_name = serializers.CharField(source="settings.partner1_name")
    partner2_name = serializers.CharField(source="settings.partner2_name")
    hero_year_label = serializers.CharField(source="settings.hero_year_label")
    story_start_date = serializers.DateField(source="settings.story_start_date")
    beginning_text = serializers.CharField(source="settings.beginning_text")
    letter_text = serializers.CharField(source="settings.letter_text")
    letter_signature = serializers.CharField(source="settings.letter_signature")
    memory_cards = MemoryCardSerializer(many=True, read_only=True)
    gallery_photos = GalleryPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = Website
        fields = [
            "slug",
            "partner1_name",
            "partner2_name",
            "hero_year_label",
            "story_start_date",
            "beginning_text",
            "letter_text",
            "letter_signature",
            "memory_cards",
            "gallery_photos",
        ]


class VerifyPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
