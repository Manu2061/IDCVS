from django.urls import path

from . import views

app_name = "citizens"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("apply/", views.apply, name="apply"),
    path("track/", views.track_status, name="track_status"),
    path("application/<int:pk>/", views.application_detail, name="application_detail"),
    path("application/<int:pk>/appointment/", views.book_appointment, name="book_appointment"),
    path("profile/", views.profile, name="profile"),

]
