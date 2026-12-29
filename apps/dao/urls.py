from django.urls import path
from . import views

app_name = "dao"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("applications/", views.applications, name="applications"),
    path("appointments/", views.appointments, name="appointments"),



    path(
        "application/<int:pk>/",
        views.review_application,
        name="review_application",
    ),

    path(
        "application/<int:pk>/issue/",
        views.issue_citizenship,
        name="issue_citizenship",
    ),


]
