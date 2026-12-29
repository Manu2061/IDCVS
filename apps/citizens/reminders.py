from datetime import datetime, timedelta

from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings

from .models import Appointment


def send_appointment_reminders():
    now = timezone.now()

    appointments = Appointment.objects.filter(
        reminder_sent=False,
        slot__is_active=True,
    )

    for appointment in appointments:

        appointment_datetime = timezone.make_aware(
            datetime.combine(
                appointment.slot.date,
                appointment.slot.time
            )
        )

        difference = appointment_datetime - now

        if timedelta(minutes=55) <= difference <= timedelta(hours=1):

            application = appointment.application

            send_mail(
                subject="IDCVS Appointment Reminder",
                message=f"""
Dear {application.full_name},

This is a reminder that your citizenship appointment is in approximately 1 hour.

Appointment Details

Date: {appointment.slot.date}
Time: {appointment.slot.time}

Please bring the ORIGINAL copies of the following documents:

• Birth Certificate
• Passport Size Photo
• Mother's Citizenship
• Father's Citizenship
• Witness verification documents(copy)

Please arrive 15 minutes before your appointment.

Thank you.

District Administration Office
IDCVS
""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[application.citizen.email],
                fail_silently=False,
            )

            appointment.reminder_sent = True
            appointment.save()
