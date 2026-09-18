from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.media_content.models import VideoClip
from apps.memories.models import GalleryPhoto, MemoryCard

from .forms import (
    GalleryPhotoForm,
    MemoryCardForm,
    SitePasswordForm,
    VideoClipForm,
    WebsiteSettingsForm,
)
from .models import Website, WebsiteSettings

SESSION_UNLOCKED_KEY = "unlocked_website_ids"


# ---------------------------------------------------------------------------
# Public, password-protected memory site
# ---------------------------------------------------------------------------

def public_website(request, slug):
    """
    GET  -> if this website is already unlocked in the session, render the
            full page; otherwise render the password form.
    POST -> check the submitted password against the hash stored in
            WebsiteSettings (never compared client-side in JS anymore).
    """
    website = get_object_or_404(Website.objects.public(), slug=slug)

    # A Website can exist in /admin/ without its WebsiteSettings row filled
    # in yet (Platform Admin created the website but hasn't finished setup).
    # Show a friendly "not ready" page instead of a 500 error to visitors.
    try:
        settings_obj = website.settings
    except WebsiteSettings.DoesNotExist:
        return render(request, "public/not_ready.html", {"website": website})

    unlocked_ids = request.session.get(SESSION_UNLOCKED_KEY, [])
    is_unlocked = website.id in unlocked_ids

    if request.method == "POST" and not is_unlocked:
        form = SitePasswordForm(request.POST)
        if form.is_valid() and settings_obj.check_site_password(form.cleaned_data["password"]):
            unlocked_ids.append(website.id)
            request.session[SESSION_UNLOCKED_KEY] = unlocked_ids
            is_unlocked = True
        else:
            form.add_error("password", "Incorrect password")
    else:
        form = SitePasswordForm()

    if not is_unlocked:
        return render(request, "public/password_gate.html", {"form": form, "website": website})

    context = {
        "website": website,
        "settings": settings_obj,
        "memory_cards": website.memory_cards.all(),
        "gallery_photos": website.gallery_photos.all()[:4],
        "video_clip": getattr(website, "video_clip", None),
    }
    return render(request, "public/website_detail.html", context)


# ---------------------------------------------------------------------------
# Client dashboard — every view below requires a logged-in Client and only
# ever touches that client's own website (see get_current_website).
# ---------------------------------------------------------------------------

def client_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not hasattr(request.user, "client") or not request.user.client.is_active:
            messages.error(request, "This account is not an active client account.")
            return redirect("clients:login")
        return view_func(request, *args, **kwargs)

    return wrapper


def get_current_website(request):
    """The one place dashboard views ask 'which website am I editing?'."""
    return request.user.client.websites.first()


def require_website(view_func):
    """
    Guards every dashboard view below dashboard() itself: if this client has
    no Website row yet (not created in /admin/ yet, or Django can't find it),
    show a clear message instead of an AttributeError crash.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        website = get_current_website(request)
        if website is None:
            messages.error(
                request,
                "No website is linked to your account yet. Please contact zekra.store77.",
            )
            return redirect("clients:dashboard")
        return view_func(request, website, *args, **kwargs)

    return wrapper


@client_required
def dashboard(request):
    website = get_current_website(request)
    return render(request, "clients/dashboard.html", {"website": website})


@client_required
@require_website
def edit_settings(request, website):
    # A Website can exist without its WebsiteSettings row yet (e.g. created
    # in /admin/ but the inline wasn't filled in) — create an empty one on
    # first visit so the client can fill it in here instead of crashing.
    instance, _ = WebsiteSettings.objects.get_or_create(
        website=website,
        defaults={"story_start_date": timezone.now().date()},
    )
    if request.method == "POST":
        form = WebsiteSettingsForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Website settings updated.")
            return redirect("clients:dashboard")
    else:
        form = WebsiteSettingsForm(instance=instance)
    return render(request, "clients/edit_settings.html", {"form": form, "website": website})


@client_required
@require_website
def manage_memory_cards(request, website):
    if request.method == "POST":
        form = MemoryCardForm(request.POST, request.FILES)
        if form.is_valid():
            card = form.save(commit=False)
            card.website = website
            card.save()
            messages.success(request, "Memory card added.")
            return redirect("clients:manage_memory_cards")
    else:
        form = MemoryCardForm()
    cards = website.memory_cards.all()
    return render(request, "clients/manage_memory_cards.html", {"form": form, "cards": cards})


@client_required
@require_POST
@require_website
def delete_memory_card(request, website, pk):
    # Scoped to this client's website — a client can never delete another
    # client's card even by guessing an id, because of this filter.
    card = get_object_or_404(MemoryCard, pk=pk, website=website)
    card.delete()
    messages.success(request, "Memory card removed.")
    return redirect("clients:manage_memory_cards")


@client_required
@require_website
def manage_gallery(request, website):
    if request.method == "POST":
        form = GalleryPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.website = website
            photo.save()
            messages.success(request, "Gallery photo added.")
            return redirect("clients:manage_gallery")
    else:
        form = GalleryPhotoForm()
    photos = website.gallery_photos.all()
    return render(request, "clients/manage_gallery.html", {"form": form, "photos": photos})


@client_required
@require_POST
@require_website
def delete_gallery_photo(request, website, pk):
    photo = get_object_or_404(GalleryPhoto, pk=pk, website=website)
    photo.delete()
    messages.success(request, "Gallery photo removed.")
    return redirect("clients:manage_gallery")


@client_required
@require_website
def manage_video(request, website):
    # A Website can have at most one VideoClip (OneToOneField) — get the
    # existing one or start a blank, unsaved instance for the form.
    instance = getattr(website, "video_clip", None) or VideoClip(website=website)
    if request.method == "POST":
        form = VideoClipForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            clip = form.save(commit=False)
            clip.website = website
            clip.save()
            messages.success(request, "Video updated.")
            return redirect("clients:manage_video")
    else:
        form = VideoClipForm(instance=instance)
    return render(request, "clients/manage_video.html", {"form": form, "video_clip": instance if instance.pk else None})


@client_required
@require_POST
@require_website
def delete_video(request, website):
    video_clip = getattr(website, "video_clip", None)
    if video_clip:
        video_clip.delete()
        messages.success(request, "Video removed.")
    return redirect("clients:manage_video")