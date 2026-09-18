from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("dashboard/memory-cards", views.MemoryCardViewSet, basename="memory-card")
router.register("dashboard/gallery", views.GalleryPhotoViewSet, basename="gallery-photo")

urlpatterns = [
    path("auth/token/", obtain_auth_token, name="api-token-auth"),
    path("dashboard/website-settings/", views.MyWebsiteSettingsView.as_view(), name="my-website-settings"),
    path("public/websites/<slug:slug>/", views.PublicWebsiteDetailView.as_view(), name="public-website-detail"),
    path(
        "public/websites/<slug:slug>/verify-password/",
        views.VerifyWebsitePasswordView.as_view(),
        name="verify-website-password",
    ),
    path("", include(router.urls)),
]
