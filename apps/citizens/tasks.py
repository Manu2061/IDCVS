from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta

from .models import Appointment


def send_appointment_reminders():

    now = timezone.now()

    target = now + timedelta(hours=1)

    appointments = Appointment.objects.filter(
        slot__date=target.date(),
        slot__time__hour=target.hour,
    )

    for appointment in appointments:

        user = appointment.application.citizen

        send_mail(
            subject="IDCVS Appointment Reminder",

            message=f"""
Dear {user.username},

This is a reminder that your appointment is scheduled in one hour.

Date:
{appointment.slot.date}

Time:
{appointment.slot.time}

Please bring all ORIGINAL documents that you uploaded:

- Birth Certificate
- Passport Size Photo
- Father's Citizenship
- Mother's Citizenship
- Extra Documents (if any)
- Witness Verification Documents

Please arrive 15 minutes early.

Thank you.
IDCVS
            """,

            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )
