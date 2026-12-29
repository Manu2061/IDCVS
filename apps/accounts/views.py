from django.contrib import messages
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render

from .forms import CitizenRegisterForm, OTPVerifyForm
from .models import EmailOTP
from .utils import generate_otp, send_otp_email


User = get_user_model()


def register(request):
    if request.method == "POST":
        form = CitizenRegisterForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data["email"]

            # Prevent duplicate email registration
            if User.objects.filter(email=email).exists():
                messages.error(
                    request,
                    "An account with this email already exists."
                )
                return render(
                    request,
                    "accounts/register.html",
                    {"form": form}
                )

            request.session["pending_user"] = {
                "username": form.cleaned_data["username"],
                "email": email,
                "password": form.cleaned_data["password1"],
            }

            otp = generate_otp()

            EmailOTP.objects.update_or_create(
                email=email,
                defaults={"otp": otp},
            )

            send_otp_email(email, otp)

            messages.success(
                request,
                f"A verification code was sent to {email}."
            )

            return redirect("accounts:verify_otp")

    else:
        form = CitizenRegisterForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )




def verify_otp(request):

    pending = request.session.get("pending_user")

    if not pending:
        messages.error(request, "Please register first.")
        return redirect("accounts:register")


    if request.method == "POST":

        form = OTPVerifyForm(request.POST)

        if form.is_valid():

            entered_otp = form.cleaned_data["otp"]

            try:
                record = EmailOTP.objects.get(
                    email=pending["email"]
                )

            except EmailOTP.DoesNotExist:
                messages.error(request, "OTP not found.")
                return redirect("accounts:register")


            if record.is_expired():

                messages.error(request, "OTP expired.")

                record.delete()

                del request.session["pending_user"]

                return redirect("accounts:register")


            if entered_otp != record.otp:

                messages.error(
                    request,
                    "Incorrect OTP."
                )

                return render(
                    request,
                    "accounts/verify_otp.html",
                    {"form": form}
                )


            user = User.objects.create_user(

                username=pending["username"],

                email=pending["email"],

                password=pending["password"],

            )


            record.delete()

            del request.session["pending_user"]


            login(request, user)


            messages.success(
                request,
                "Email verified! Welcome to IDCVS."
            )


            return redirect("citizens:dashboard")


    else:

        form = OTPVerifyForm()


    return render(
        request,
        "accounts/verify_otp.html",
        {"form": form}
    )



def resend_otp(request):

    pending = request.session.get("pending_user")

    if not pending:

        messages.error(request, "Please register first.")

        return redirect("accounts:register")


    otp = generate_otp()


    EmailOTP.objects.update_or_create(

        email=pending["email"],

        defaults={"otp": otp},

    )


    send_otp_email(
        pending["email"],
        otp
    )


    messages.success(
        request,
        "A new code has been sent."
    )


    return redirect("accounts:verify_otp")



def login_view(request):

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )


        if form.is_valid():

            user = form.get_user()

            login(request, user)


            print("USERNAME:", user.username)

            print(
                "GROUPS:",
                list(
                    user.groups.values_list(
                        "name",
                        flat=True
                    )
                )
            )


            # Ward
            if user.groups.filter(
                name="Ward Officers"
            ).exists():

                return redirect(
                    "ward:dashboard"
                )


            # DAO
            elif user.groups.filter(
                name="DAO Officers"
            ).exists():

                return redirect(
                    "dao:dashboard"
                )


            # Citizen
            elif user.groups.filter(
                name="Citizen"
            ).exists():

                return redirect(
                    "citizens:dashboard"
                )


            else:
                print("NO GROUP FOUND")
                return redirect(
                    "citizens:dashboard"
                )



    else:
        form = AuthenticationForm()


    return render(
        request,
        "accounts/login.html",
        {
            "form": form
        }
    )



def logout_view(request):

    logout(request)

    return redirect(
        "accounts:login"
    )



def home_redirect(request):

    if not request.user.is_authenticated:
        return redirect("accounts:login")

    user = request.user

    if user.groups.filter(name="Ward Officers").exists():
        return redirect("ward:dashboard")

    elif user.groups.filter(name="DAO Officers").exists():
        return redirect("dao:dashboard")

    elif user.groups.filter(name="Citizen").exists():
        return redirect("citizens:dashboard")

    return redirect("accounts:login")
