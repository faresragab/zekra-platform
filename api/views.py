from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.clients.models import Website
from apps.clients.permissions import ClientOwnedModelViewSet, IsClientUser
from apps.memories.models import GalleryPhoto, MemoryCard

from .serializers import (
    GalleryPhotoSerializer,
    MemoryCardSerializer,
    PublicWebsiteSerializer,
    VerifyPasswordSerializer,
    WebsiteSettingsSerializer,
)


# --- Client dashboard API (auth required, tenant-isolated) ------------------

class MemoryCardViewSet(ClientOwnedModelViewSet):
    model = MemoryCard
    serializer_class = MemoryCardSerializer


class GalleryPhotoViewSet(ClientOwnedModelViewSet):
    model = GalleryPhoto
    serializer_class = GalleryPhotoSerializer


class MyWebsiteSettingsView(generics.RetrieveUpdateAPIView):
    """GET/PATCH the logged-in client's own website settings — nothing else."""

    serializer_class = WebsiteSettingsSerializer
    permission_classes = [IsClientUser]

    def get_object(self):
        website = self.request.user.client.websites.get()
        return website.settings


# --- Public API (no auth; read-only; scoped strictly by slug) ---------------

class PublicWebsiteDetailView(generics.RetrieveAPIView):
    """
    Public-facing data for one website. Only ACTIVE websites are ever
    reachable here, and only by slug — never by numeric id — so nobody can
    enumerate other clients' websites.
    """

    serializer_class = PublicWebsiteSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Website.objects.public()


class VerifyWebsitePasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, slug):
        website = get_object_or_404(Website.objects.public(), slug=slug)
        serializer = VerifyPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        is_correct = website.settings.check_site_password(serializer.validated_data["password"])
        if not is_correct:
            return Response({"detail": "Incorrect password."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Unlocked."}, status=status.HTTP_200_OK)
