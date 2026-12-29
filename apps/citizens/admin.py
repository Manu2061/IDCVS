
from django.contrib import admin

from .models import (
    Appointment,
    AppointmentSlot,
    AuditLog,
    CitizenshipApplication,
    CitizenProfile,
    WitnessVerification,
)


@admin.register(CitizenshipApplication)
class CitizenshipApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "application_id",
        "full_name",
        "ward_number",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "ward_number",
    )
    search_fields = (
        "full_name",
        "citizen__username",
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "application",
        "slot",
        "created_at",
    )
    list_filter = ("slot",)
    search_fields = ("application__full_name",)


@admin.register(AppointmentSlot)
class AppointmentSlotAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "time",
        "capacity",
        "booked",
        "available",
        "is_active",
    )
    list_filter = (
        "date",
        "is_active",
    )
    ordering = ("date", "time")


@admin.register(CitizenProfile)
class CitizenProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "full_name",
        "phone_number",
    )


@admin.register(WitnessVerification)
class WitnessVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "application",
        "uploaded_at",
    )


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "application",
        "actor",
        "actor_role",
        "action",
        "previous_status",
        "new_status",
        "created_at",
    )

    list_filter = (
        "action",
        "actor_role",
        "created_at",
    )

    search_fields = (
        "application__application_id",
        "application__full_name",
        "actor__username",
        "remarks",
    )

    ordering = ("-created_at",)

    list_select_related = (
        "application",
        "actor",
    )

    readonly_fields = (
        "application",
        "actor",
        "actor_role",
        "action",
        "previous_status",
        "new_status",
        "remarks",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
