from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from .tasks import send_appointment_reminders

scheduler = BackgroundScheduler()

scheduler.add_job(
    send_appointment_reminders,
    trigger=IntervalTrigger(minutes=1),
    id="appointment_reminder",
    replace_existing=True,
)
