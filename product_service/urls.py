from django.contrib import admin
from django.urls import include, path

from api.health import health_check
from api.views import dashboard

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health"),
    path("api/", include("api.urls")),
]
