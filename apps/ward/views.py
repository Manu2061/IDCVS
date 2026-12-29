from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction

from apps.citizens.models import AuditLog, CitizenshipApplication

def is_ward_officer(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name="Ward Officers").exists())


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if is_ward_officer(user):
                login(request, user)
                return redirect("ward:dashboard")
            messages.error(request, "This account is not allowed to access the ward dashboard.")
    else:
        form = AuthenticationForm()
    return render(request, "ward/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required(login_url="accounts:login")
@user_passes_test(is_ward_officer, login_url="accounts:login")
def dashboard(request):

    pending_applications = CitizenshipApplication.objects.filter(
        status=CitizenshipApplication.Status.SUBMITTED
    ).order_by("-created_at")

    approved_count = CitizenshipApplication.objects.filter(status=CitizenshipApplication.Status.WARD_APPROVED).count()
    rejected_count = CitizenshipApplication.objects.filter(status=CitizenshipApplication.Status.WARD_REJECTED).count()

    context = {
        "theme": "green",
        "role": "Ward Officer",
        "user_label": request.user.username,
        "nav_items": [
            {"icon": "D", "label": "Dashboard", "url": "ward:dashboard"},
            {"icon": "A", "label": "Applications", "url": "ward:applications"},
            {"icon": "V", "label": "Verification"},
            {"icon": "Rj", "label": "Rejected"},
            {"icon": "R", "label": "Reports"},
            {"icon": "L", "label": "Logout", "url": "ward:logout"},
        ],
        "pending_applications": pending_applications,
        "total_count": CitizenshipApplication.objects.count(),
        "approved_count": approved_count,
        "rejected_count": rejected_count,
    }
    return render(request, "ward/dashboard.html", context)



@login_required(login_url="accounts:login")
@user_passes_test(is_ward_officer, login_url="accounts:login")
def applications(request):
    applications = CitizenshipApplication.objects.all().order_by("-created_at")

    context = {
        "applications": applications,
        "theme": "green",
        "role": "Ward Officer",
        "user_label": request.user.username,
    }

    return render(request, "ward/applications.html", context)




@login_required(login_url="accounts:login")
@user_passes_test(is_ward_officer, login_url="accounts:login")
def review_application(request, pk):

    if request.method == "POST":

        with transaction.atomic():

            application = get_object_or_404(
                CitizenshipApplication.objects.select_for_update(),
                pk=pk
            )

            # Only submitted applications can be reviewed.
            if application.status != CitizenshipApplication.Status.SUBMITTED:
                messages.error(
                    request,
                    "This application has already been reviewed or processed."
                )
                return redirect("ward:dashboard")

            action = request.POST.get("action")
            note = request.POST.get("note", "").strip()

            if action not in ["approve", "reject"]:
                messages.error(request, "Invalid action.")
                return redirect("ward:dashboard")

            previous_status = application.status

            if action == "approve":

                application.approve_by_ward(note)

                audit_action = AuditLog.Action.APPROVED
                remarks = note or "Application approved by ward."

                success_message = (
                    "Application approved and virtual recommendation "
                    "letter sent to DAO."
                )

            else:

                rejection_note = note or "Application rejected by ward."

                application.reject_by_ward(rejection_note)

                audit_action = AuditLog.Action.REJECTED
                remarks = rejection_note

                success_message = "Application rejected by ward."

            application.save()

            AuditLog.objects.create(
                application=application,
                actor=request.user,
                actor_role="Ward Officer",
                action=audit_action,
                previous_status=previous_status,
                new_status=application.status,
                remarks=remarks,
            )

        if action == "approve":
            messages.success(request, success_message)
        else:
            messages.warning(request, success_message)

        return redirect("ward:dashboard")

    application = get_object_or_404(
        CitizenshipApplication,
        pk=pk
    )

    if application.status != CitizenshipApplication.Status.SUBMITTED:
        messages.error(
            request,
            "This application is not available for Ward review."
        )
        return redirect("ward:dashboard")

    return render(
        request,
        "ward/review_application.html",
        {"application": application},
    )
