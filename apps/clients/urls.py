from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "clients"

urlpatterns = [
    # --- Client dashboard (server-rendered, Django templates) ---
    path("dashboard/login/", auth_views.LoginView.as_view(template_name="clients/login.html"), name="login"),
    path("dashboard/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/settings/", views.edit_settings, name="edit_settings"),
    path("dashboard/memory-cards/", views.manage_memory_cards, name="manage_memory_cards"),
    path("dashboard/memory-cards/<int:pk>/delete/", views.delete_memory_card, name="delete_memory_card"),
    path("dashboard/gallery/", views.manage_gallery, name="manage_gallery"),
    path("dashboard/gallery/<int:pk>/delete/", views.delete_gallery_photo, name="delete_gallery_photo"),
    path("dashboard/video/", views.manage_video, name="manage_video"),
    path("dashboard/video/delete/", views.delete_video, name="delete_video"),

    # --- Public, password-protected memory sites: zekra.store/<slug>/ ---
    path("<slug:slug>/", views.public_website, name="public_website"),
]
