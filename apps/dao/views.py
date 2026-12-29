from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction

from apps.citizens.models import AuditLog, CitizenshipApplication


def is_dao_officer(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name="DAO Officers").exists())


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if is_dao_officer(user):
                login(request, user)
                return redirect("dao:dashboard")
            messages.error(request, "This account is not allowed to access the DAO dashboard.")
    else:
        form = AuthenticationForm()
    return render(request, "dao/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required(login_url="accounts:login")

@user_passes_test(is_dao_officer, login_url="accounts:login")
def dashboard(request):
    verification_applications = CitizenshipApplication.objects.filter(
        status=CitizenshipApplication.Status.WARD_APPROVED
    ).order_by("-updated_at")
    appointment_applications = CitizenshipApplication.objects.filter(
        status=CitizenshipApplication.Status.APPOINTMENT_BOOKED
    ).select_related("appointment")
    context = {
        "theme": "purple",
        "role": "DAO Officer",
        "user_label": request.user.username,
        "nav_items": [
            {"icon": "D", "label": "Dashboard", "url": "dao:dashboard"},
            {"icon": "A", "label": "Applications", "url": "dao:applications"},
            {"icon": "Ap", "label": "Appointments", "url": "dao:appointments"},
            {"icon": "Rj", "label": "Rejected"},
            {"icon": "I", "label": "Citizenship Issue"},
            {"icon": "R", "label": "Reports"},
            {"icon": "L", "label": "Logout", "url": "accounts:logout"},
        ],
        "verification_applications": verification_applications,
        "appointment_applications": appointment_applications,
        "from_ward_count": verification_applications.count(),
        "pending_count": verification_applications.count(),
        "rejected_count": verification_applications.count(),
        "approved_count": CitizenshipApplication.objects.filter(status=CitizenshipApplication.Status.DAO_APPROVED).count(),
        "issued_count": CitizenshipApplication.objects.filter(status=CitizenshipApplication.Status.CITIZENSHIP_ISSUED).count(),
    }
    return render(request, "dao/dashboard.html", context)






@login_required(login_url="accounts:login")
@user_passes_test(is_dao_officer, login_url="accounts:login")
def applications(request):

    applications = CitizenshipApplication.objects.filter(
        status__in=[
            CitizenshipApplication.Status.WARD_APPROVED,
            CitizenshipApplication.Status.DAO_APPROVED,
            CitizenshipApplication.Status.APPOINTMENT_BOOKED,
            CitizenshipApplication.Status.CITIZENSHIP_ISSUED,
            CitizenshipApplication.Status.DAO_REJECTED,
        ]
    ).order_by("-updated_at")

    context = {
        "theme": "purple",
        "role": "DAO Officer",
        "user_label": request.user.username,
        "applications": applications,
    }

    return render(request, "dao/applications.html", context)


@login_required(login_url="accounts:login")
@user_passes_test(is_dao_officer, login_url="accounts:login")
def appointments(request):

    appointments = CitizenshipApplication.objects.filter(
        status=CitizenshipApplication.Status.APPOINTMENT_BOOKED
    ).select_related("appointment", "citizen").order_by("-updated_at")

    context = {
        "theme": "purple",
        "role": "DAO Officer",
        "user_label": request.user.username,
        "appointments": appointments,
    }

    return render(request, "dao/appointments.html", context)





@login_required(login_url="accounts:login")
@user_passes_test(is_dao_officer, login_url="accounts:login")
def review_application(request, pk):

    if request.method == "POST":

        action = request.POST.get("action")
        note = request.POST.get("note", "").strip()

        if action not in ["approve", "reject"]:
            messages.error(request, "Invalid action.")
            return redirect("dao:dashboard")

        with transaction.atomic():

            application = get_object_or_404(
                CitizenshipApplication.objects.select_for_update(),
                pk=pk,
            )

            # DAO can review only Ward-approved applications.
            if application.status != CitizenshipApplication.Status.WARD_APPROVED:
                messages.error(
                    request,
                    "This application is no longer available for DAO review."
                )
                return redirect("dao:dashboard")

            previous_status = application.status

            if action == "approve":

                application.approve_by_dao(
                    note or "DAO verified and approved. Citizen can book appointment."
                )

                audit_action = AuditLog.Action.APPROVED
                remarks = note or "DAO verified and approved."
                success_message = (
                    "DAO approved the application and generated a QR slip."
                )

            else:

                rejection_note = note or "DAO rejected the application."

                application.reject_by_dao(rejection_note)

                audit_action = AuditLog.Action.REJECTED
                remarks = rejection_note
                success_message = "Application rejected by DAO."

            application.save()

            AuditLog.objects.create(
                application=application,
                actor=request.user,
                actor_role="DAO Officer",
                action=audit_action,
                previous_status=previous_status,
                new_status=application.status,
                remarks=remarks,
            )

        if action == "approve":
            messages.success(request, success_message)
        else:
            messages.warning(request, success_message)

        return redirect("dao:dashboard")

    application = get_object_or_404(
        CitizenshipApplication,
        pk=pk,
    )

    if application.status != CitizenshipApplication.Status.WARD_APPROVED:
        messages.error(
            request,
            "This application is no longer available for DAO review."
        )
        return redirect("dao:dashboard")

    return render(
        request,
        "dao/review_application.html",
        {"application": application},
    )



@login_required(login_url="accounts:login")
@user_passes_test(is_dao_officer, login_url="accounts:login")
def issue_citizenship(request, pk):

    if request.method == "POST":

        note = request.POST.get("note", "").strip()

        with transaction.atomic():

            application = get_object_or_404(
                CitizenshipApplication.objects.select_for_update(),
                pk=pk,
            )

            # Only appointment-booked applications can be issued.
            if application.status != CitizenshipApplication.Status.APPOINTMENT_BOOKED:
                messages.error(
                    request,
                    "Citizenship cannot be issued for this application."
                )
                return redirect("dao:dashboard")

            previous_status = application.status

            application.issue_citizenship(note)
            application.save()

            AuditLog.objects.create(
                application=application,
                actor=request.user,
                actor_role="DAO Officer",
                action=AuditLog.Action.ISSUED,
                previous_status=previous_status,
                new_status=application.status,
                remarks=note or "Citizenship issued successfully.",
            )

        messages.success(request, "Citizenship issued successfully.")
        return redirect("dao:dashboard")

    application = get_object_or_404(
        CitizenshipApplication,
        pk=pk,
        status=CitizenshipApplication.Status.APPOINTMENT_BOOKED,
    )

    return render(
        request,
        "dao/issue_citizenship.html",
        {"application": application},
    )
