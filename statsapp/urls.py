from django.urls import path
from . import views_web

urlpatterns = [
    path("", views_web.dashboard, name="dashboard"),
    path("datasets/new/", views_web.dataset_create, name="dataset_create"),
    path("datasets/<int:pk>/", views_web.dataset_detail, name="dataset_detail"),
    path("datasets/<int:pk>/delete/", views_web.dataset_delete, name="dataset_delete"),
    path("settings/", views_web.settings_view, name="settings"),
]
