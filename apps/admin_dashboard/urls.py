from django.urls import path
from . import views

app_name = "admin_dashboard"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),

    path("audit-history/", views.audit_history, name="audit_history"),
    path(
        "audit-history/application/<int:pk>/",
        views.application_audit_history,
        name="application_audit_history",
    ),
]
