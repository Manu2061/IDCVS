from django.urls import path

from . import views

app_name = "ward"

urlpatterns = [
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("application/<int:pk>/", views.review_application, name="review_application"),
    path("applications/", views.applications, name="applications"),
]
