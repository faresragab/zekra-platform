"""
Tenant isolation lives HERE and nowhere else.

Every dashboard ViewSet must inherit from ClientOwnedModelViewSet below
instead of DRF's plain ModelViewSet. That one base class guarantees:

  1. The user must be an authenticated Client (not a Platform Admin, not
     anonymous).
  2. get_queryset() is ALWAYS filtered down to objects belonging to the
     logged-in client's website — there is no code path that can return
     another client's data, because nobody queries the model directly.

If a new dashboard endpoint is added later, as long as it inherits from
ClientOwnedModelViewSet, isolation is automatic — a developer would have to
deliberately bypass this base class to introduce a data leak.
"""

from rest_framework import permissions, viewsets


class IsClientUser(permissions.BasePermission):
    """Allows access only to logged-in Clients (role == 'client')."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "client"
            and hasattr(request.user, "client")
            and request.user.client.is_active
        )


class ClientOwnedModelViewSet(viewsets.ModelViewSet):
    """
    Base class for every "my website's content" endpoint (memory cards,
    gallery photos, video, etc.).

    Subclasses just set:
        model = MemoryCard
        serializer_class = MemoryCardSerializer
        website_field = "website"   # the FK/O2O name pointing at Website

    and get_queryset()/perform_create() are handled here so no subclass can
    forget to filter by the current client.
    """

    permission_classes = [IsClientUser]
    website_field = "website"

    def _current_website(self):
        # For now each Client has exactly one Website. If multi-website
        # clients are introduced later, this is the one place to change.
        return self.request.user.client.websites.get()

    def get_queryset(self):
        website = self._current_website()
        return self.model.objects.filter(**{self.website_field: website})

    def perform_create(self, serializer):
        website = self._current_website()
        serializer.save(**{self.website_field: website})
