from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from apps.accounts.views import home_redirect

urlpatterns = [
    path("", home_redirect, name="home"),
    path("admin/", admin.site.urls),
    path("system-admin/", include("apps.admin_dashboard.urls")),
    path("citizen/", include("apps.citizens.urls")),
    path("ward/", include("apps.ward.urls")),
    path("dao/", include("apps.dao.urls")),
    path("accounts/", include("apps.accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
