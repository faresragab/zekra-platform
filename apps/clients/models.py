from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import models
from django.utils.text import slugify

from .storage_paths import music_path


class Client(models.Model):
    """
    A paying customer of the platform. One Client = one login (`user`).
    A Client can own one or more Websites (see Website below).
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="client"
    )
    display_name = models.CharField(max_length=150)
    is_active = models.BooleanField(
        default=True,
        help_text="Platform Admin can deactivate a client without deleting their data.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name


class WebsiteQuerySet(models.QuerySet):
    def for_client(self, client: Client):
        """
        The single choke point every client-facing view/endpoint must use.
        Never query Website.objects.filter(...) directly in a client-facing
        view — always go through this so isolation can't be forgotten.
        """
        return self.filter(client=client)

    def public(self):
        return self.filter(is_active=True)


class Website(models.Model):
    """
    One memory-site belonging to a Client, identified publicly by `slug`.
    Example: slug="omar-and-sara" -> zekra.store/omar-and-sara/
    """

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="websites")
    slug = models.SlugField(max_length=80, unique=True)
    is_active = models.BooleanField(
        default=True, help_text="Inactive websites return 404 on the public site."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = WebsiteQuerySet.as_manager()

    def __str__(self):
        return f"{self.slug} ({self.client.display_name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.client.display_name}-{self.pk or ''}")
        super().save(*args, **kwargs)


class WebsiteSettings(models.Model):
    """
    All the content that used to be hard-coded in the Omar & Sara template:
    names, dates, texts, and the site password. One-to-one with Website so
    every website has exactly one settings row.
    """

    website = models.OneToOneField(Website, on_delete=models.CASCADE, related_name="settings")

    partner1_name = models.CharField(max_length=100)
    partner2_name = models.CharField(max_length=100)
    hero_year_label = models.CharField(
        max_length=50, blank=True, help_text='e.g. "OUR STORY · 2026"'
    )
    story_start_date = models.DateField(
        help_text="Used to calculate the live day/hour/minute/second counter."
    )

    beginning_text = models.TextField(blank=True)
    letter_text = models.TextField(blank=True)
    letter_signature = models.CharField(max_length=100, blank=True)

    # Never store the raw password — only its hash. Set/verify via the
    # helper methods below so no other code ever hashes/compares it directly.
    site_password_hash = models.CharField(max_length=255)

    background_music = models.FileField(
        upload_to=music_path,
        blank=True,
        null=True,
    )

    updated_at = models.DateTimeField(auto_now=True)

    def set_site_password(self, raw_password: str) -> None:
        self.site_password_hash = make_password(raw_password)

    def check_site_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.site_password_hash)

    def __str__(self):
        return f"Settings for {self.website.slug}"
