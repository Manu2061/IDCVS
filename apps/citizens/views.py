from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import AppointmentSlot
from .forms import validate_uploaded_document

from .forms import AppointmentForm, CitizenRegisterForm, CitizenshipApplicationForm
from .models import CitizenshipApplication , WitnessVerification

from .models import CitizenProfile
from .forms import CitizenProfileForm

from .models import Appointment
from .forms import AppointmentForm

def register(request):
    if request.method == "POST":
        form = CitizenRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("citizens:dashboard")
    else:
        form = CitizenRegisterForm()
    return render(request, "citizens/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("citizens:dashboard")
    else:
        form = AuthenticationForm()
    return render(request, "citizens/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required
def dashboard(request):
    applications = CitizenshipApplication.objects.filter(citizen=request.user).order_by("-created_at")
    context = {
        "theme": "blue",
        "role": "Citizen",
        "user_label": request.user.username,
        "nav_items": [
            {"icon": "D", "label": "Dashboard", "url": "citizens:dashboard"},
            {"icon": "A", "label": "Apply", "url": "citizens:apply"},
            {"icon": "T", "label": "Track Status", "url": "citizens:track_status"},
            {"icon": "L", "label": "Logout", "url": "citizens:logout"},
        ],
        "applications": applications,
    }
    return render(request, "citizens/dashboard.html", context)


@login_required
def track_status(request):
    applications = CitizenshipApplication.objects.filter(citizen=request.user).order_by("-created_at")
    status_steps = [
        CitizenshipApplication.Status.SUBMITTED,
        CitizenshipApplication.Status.WARD_APPROVED,
        CitizenshipApplication.Status.DAO_APPROVED,
        CitizenshipApplication.Status.APPOINTMENT_BOOKED,
        CitizenshipApplication.Status.CITIZENSHIP_ISSUED,
    ]
    return render(
        request,
        "citizens/track_status.html",
        {"applications": applications, "status_steps": status_steps},
    )





@login_required
def apply(request):
    if request.method == "POST":
        form = CitizenshipApplicationForm(request.POST, request.FILES)

        witness_images = request.FILES.getlist("witness_images")
        is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

        form_valid = form.is_valid()

        errors = {
            field: [error["message"] for error in field_errors]
            for field, field_errors in form.errors.get_json_data().items()
        }

        # Require exactly 3 witness images.
        if len(witness_images) != 3:
            errors["witness_images"] = [
                "Please upload exactly 3 witness verification images."
            ]

        else:
            # Check each witness image separately.
            for index, image in enumerate(witness_images, start=1):
                try:
                    validate_uploaded_document(image, "citizenship")

                except ValidationError as error:
                    errors[f"witness_image_{index}"] = error.messages

        if not form_valid or errors:
            if is_ajax:
                return JsonResponse(
                    {"success": False, "errors": errors},
                    status=400,
                )

            return render(
                request,
                "citizens/apply.html",
                {"form": form},
            )

        # Save only after all documents pass validation.
        application = form.save(commit=False)
        application.citizen = request.user
        application.save()

        for image in witness_images:
            WitnessVerification.objects.create(
                application=application,
                image=image,
            )

        if is_ajax:
            return JsonResponse({
                "success": True,
                "redirect_url": reverse(
                    "citizens:application_detail",
                    kwargs={"pk": application.pk},
                ),
            })

        messages.success(
            request,
            "Application submitted to the ward for verification."
        )

        return redirect(
            "citizens:application_detail",
            pk=application.pk,
        )

    form = CitizenshipApplicationForm()

    return render(
        request,
        "citizens/apply.html",
        {"form": form},
    )





@login_required
def application_detail(request, pk):
    application = get_object_or_404(CitizenshipApplication, pk=pk, citizen=request.user)
    return render(request, "citizens/application_detail.html", {"application": application})




@login_required
def book_appointment(request, pk):
    if request.method == "POST":
        form = AppointmentForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Please select a valid appointment slot.")
            return render(
                request,
                "citizens/book_appointment.html",
                {
                    "application": get_object_or_404(
                        CitizenshipApplication,
                        pk=pk,
                        citizen=request.user,
                    ),
                    "form": form,
                },
            )

        try:
            with transaction.atomic():

                # Lock the application to prevent duplicate booking.
                application = get_object_or_404(
                    CitizenshipApplication.objects.select_for_update(),
                    pk=pk,
                    citizen=request.user,
                )

                if application.status != CitizenshipApplication.Status.DAO_APPROVED:
                    messages.error(
                        request,
                        "Your application is not approved for appointment booking."
                    )
                    return redirect(
                        "citizens:application_detail",
                        pk=application.pk,
                    )

                if Appointment.objects.filter(application=application).exists():
                    messages.warning(request, "Appointment already booked.")
                    return redirect(
                        "citizens:application_detail",
                        pk=application.pk,
                    )

                # Lock the selected slot.
                slot_id = form.cleaned_data["slot"].pk

                slot = get_object_or_404(
                    AppointmentSlot.objects.select_for_update(),
                    pk=slot_id,
                    is_active=True,
                )

                # Check capacity after acquiring the lock.
                if slot.booked >= slot.capacity:
                    messages.error(
                        request,
                        "Selected appointment slot is already full."
                    )
                    return redirect(
                        "citizens:book_appointment",
                        pk=application.pk,
                    )

                # Generate token while the slot is locked.
                token = (
                    Appointment.objects.filter(slot=slot)
                    .count() + 1
                )

                # Create appointment.
                Appointment.objects.create(
                    application=application,
                    slot=slot,
                    token_number=token,
                )

                # Update slot capacity.
                slot.booked += 1
                slot.save(update_fields=["booked"])

                # Update application status.
                application.status = (
                    CitizenshipApplication.Status.APPOINTMENT_BOOKED
                )
                application.save(update_fields=["status", "updated_at"])

            messages.success(
                request,
                f"Appointment booked successfully! Your token number is {token}."
            )

            return redirect(
                "citizens:application_detail",
                pk=application.pk,
            )

        except Exception:
            messages.error(
                request,
                "Something went wrong while booking. Please try again."
            )
            return redirect(
                "citizens:book_appointment",
                pk=pk,
            )

    application = get_object_or_404(
        CitizenshipApplication,
        pk=pk,
        citizen=request.user,
    )

    if application.status != CitizenshipApplication.Status.DAO_APPROVED:
        messages.error(
            request,
            "Your application is not approved for appointment booking."
        )
        return redirect(
            "citizens:application_detail",
            pk=pk,
        )

    if Appointment.objects.filter(application=application).exists():
        messages.warning(request, "Appointment already booked.")
        return redirect(
            "citizens:application_detail",
            pk=pk,
        )

    form = AppointmentForm()

    return render(
        request,
        "citizens/book_appointment.html",
        {
            "application": application,
            "form": form,
        },
    )





@login_required
def profile(request):
    return render(request, "citizens/profile.html")
