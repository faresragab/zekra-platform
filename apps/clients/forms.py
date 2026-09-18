from django import forms

from apps.media_content.models import VideoClip
from apps.memories.models import GalleryPhoto, MemoryCard

from .models import WebsiteSettings


class SitePasswordForm(forms.Form):
    """Shown on the public site before any content is revealed."""

    password = forms.CharField(widget=forms.PasswordInput, label="")


class WebsiteSettingsForm(forms.ModelForm):
    new_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput,
        help_text="Leave blank to keep the current site password.",
        min_length=4,
    )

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
        ]
        widgets = {
            "story_start_date": forms.DateInput(attrs={"type": "date"}),
            "beginning_text": forms.Textarea(attrs={"rows": 3}),
            "letter_text": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # A brand-new WebsiteSettings row has no password hash yet — force
        # the client to set one now instead of silently saving a website
        # nobody (including them) can ever unlock.
        if not self.instance.site_password_hash:
            self.fields["new_password"].required = True
            self.fields["new_password"].help_text = "Set the password visitors will use to unlock your site."

    def save(self, commit=True):
        instance = super().save(commit=False)
        new_password = self.cleaned_data.get("new_password")
        if new_password:
            instance.set_site_password(new_password)
        if commit:
            instance.save()
        return instance


class MemoryCardForm(forms.ModelForm):
    class Meta:
        model = MemoryCard
        fields = ["image", "order"]


class GalleryPhotoForm(forms.ModelForm):
    class Meta:
        model = GalleryPhoto
        fields = ["image", "caption", "order"]


class VideoClipForm(forms.ModelForm):
    class Meta:
        model = VideoClip
        fields = ["video_file", "poster_image"]