"""
Central place that decides WHERE an uploaded file is stored.

Every ImageField/FileField in the project uses one of these functions as its
`upload_to`, so all client media ends up organized as:

    media/clients/<client_id>/website_<website_id>/<kind>/<filename>

Keeping this in one module (instead of writing similar `upload_to` functions
in every app) makes the folder layout consistent and easy to change later —
for example if we ever move to per-client bucket prefixes.
"""


def _base_path(instance, kind: str) -> str:
    website = getattr(instance, "website", instance)
    client_id = website.client_id
    website_id = website.pk or "new"
    return f"clients/{client_id}/website_{website_id}/{kind}"


def memory_card_path(instance, filename):
    return f"{_base_path(instance, 'memory_cards')}/{filename}"


def gallery_photo_path(instance, filename):
    return f"{_base_path(instance, 'gallery')}/{filename}"


def video_path(instance, filename):
    return f"{_base_path(instance, 'video')}/{filename}"


def video_poster_path(instance, filename):
    return f"{_base_path(instance, 'video')}/poster_{filename}"


def music_path(instance, filename):
    return f"{_base_path(instance, 'music')}/{filename}"
