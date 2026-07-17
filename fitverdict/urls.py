from django.contrib import admin
from django.urls import path, include

from verdict.views import HomeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("verdict.urls")),
    path("", HomeView.as_view(), name="home"),
]
