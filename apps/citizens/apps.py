from django.apps import AppConfig


class CitizensConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.citizens"

    def ready(self):
        from .scheduler import scheduler

        if not scheduler.running:
            scheduler.start()
