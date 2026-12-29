import random

from django.conf import settings
from django.core.mail import send_mail


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(email, otp):
    send_mail(
        subject="IDCVS Email Verification",
        message=f"""Dear Citizen,

Your verification code is:

{otp}

This OTP will expire in 5 minutes.

Do not share this code with anyone.

IDCVS""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )
