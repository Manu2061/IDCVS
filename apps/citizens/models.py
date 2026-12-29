from django.conf import settings
from django.db import models
from django.utils import timezone

class CitizenshipApplication(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted to Ward"
        WARD_APPROVED = "ward_approved", "Ward Approved"
        WARD_REJECTED = "ward_rejected", "Ward Rejected"
        DAO_APPROVED = "dao_approved", "DAO Approved"
        DAO_REJECTED = "dao_rejected", "DAO Rejected"
        APPOINTMENT_BOOKED = "appointment_booked", "Appointment Booked"
        CITIZENSHIP_ISSUED = "citizenship_issued", "Citizenship Issued"

    citizen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    full_name = models.CharField(max_length=120)

    mother_name = models.CharField(max_length=120, blank=True)

    father_name = models.CharField(max_length=120, blank=True)

    parents_marriage_certificate = models.FileField(
    upload_to="citizenship_documents/marriage_certificates/",
    blank=True,
)

    date_of_birth = models.DateField()

    ward_number = models.PositiveIntegerField()

    address = models.CharField(max_length=255)

    application_letter = models.TextField()

    birth_certificate = models.FileField(upload_to="citizenship_documents/birth_certificates/", default="")

    passportsize_photos = models.FileField(upload_to="citizenship_documents/passportsize_photos/", default="")

    mother_citizenship = models.FileField(upload_to="citizenship_documents/mother_citizenships/", default="")

    father_citizenship = models.FileField(upload_to="citizenship_documents/father_citizenships/", default="")


    document = models.FileField(upload_to="citizenship_documents/extra/", blank=True)

    status = models.CharField(max_length=32, choices=Status.choices, default=Status.SUBMITTED)

    recommendation_letter = models.TextField(blank=True)

    qr_slip_code = models.CharField(max_length=80, blank=True)

    issued_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    ward_note = models.TextField(blank=True, null=True)

    dao_note = models.TextField(blank=True, null= True )

    def __str__(self):
        return f"APP-{self.pk:06d} - {self.full_name}"

    @property
    def application_id(self):
        return f"APP-{self.pk:06d}" if self.pk else "APP-PENDING"

    def approve_by_ward(self, note):
        self.status = self.Status.WARD_APPROVED
        self.ward_note = note
        self.recommendation_letter = (
            f"To DAO Office,\n\n"
            f"Ward {self.ward_number} recommends {self.full_name} for citizenship verification. "
            f"The submitted application letter and uploaded documents have been reviewed by the ward.\n\n"
            f"Ward note: {note or 'Verified and recommended.'}\n\n"
            f"Recommendation generated virtually by IDCVS."
        )

    def reject_by_ward(self, note):
        self.status = self.Status.WARD_REJECTED
        self.ward_note = note

    def approve_by_dao(self, note):
        self.status = self.Status.DAO_APPROVED
        self.dao_note = note
        self.qr_slip_code = f"IDCVS-QR-{self.pk:06d}-{timezone.now():%Y%m%d%H%M}"

    def reject_by_dao(self, note):
        self.status = self.Status.DAO_REJECTED
        self.dao_note = note

    def issue_citizenship(self, note):
        self.status = self.Status.CITIZENSHIP_ISSUED
        self.dao_note = note or self.dao_note
        self.issued_at = timezone.now()





class CitizenProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )


    profile_photo = models.ImageField(
        upload_to="profile_photos/",
        default="profile_photos/default.png",
        blank=True,
    )

    full_name = models.CharField(max_length=100, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)
    ward_number = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.user.username


class WitnessVerification(models.Model):
    application = models.ForeignKey(
        CitizenshipApplication,
        on_delete=models.CASCADE,
        related_name="witness_documents"
    )

    image = models.ImageField(
        upload_to="citizenship_documents/witness_verification/"
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.application.application_id} Witness"



class AppointmentSlot(models.Model):
    date = models.DateField()

    time = models.TimeField()

    capacity = models.PositiveIntegerField(default=10)

    booked = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["date", "time"]
        unique_together = ("date", "time")

    @property
    def available(self):
        return self.capacity - self.booked

    @property
    def is_full(self):
        return self.booked >= self.capacity

    def __str__(self):
        return (
            f"{self.date} | "
            f"{self.time.strftime('%I:%M %p')} | "
            f"{self.available} seats left"
        )


class Appointment(models.Model):
    application = models.OneToOneField(
        CitizenshipApplication,
        on_delete=models.CASCADE,
        related_name="appointment"
    )

    slot = models.ForeignKey(
        AppointmentSlot,
        on_delete=models.CASCADE,
        related_name="appointments",
        null=True,
        blank=True,
    )

    token_number = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    reminder_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.application.application_id}"



class AuditLog(models.Model):

    class Action(models.TextChoices):
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        ISSUED = "issued", "Citizenship Issued"
        STATUS_CHANGED = "status_changed", "Status Changed"
        DOCUMENT_REVIEWED = "document_reviewed", "Document Reviewed"
        NOTE_UPDATED = "note_updated", "Note Updated"

    application = models.ForeignKey(
        CitizenshipApplication,
        on_delete=models.PROTECT,
        related_name="audit_logs"
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_actions"
    )

    actor_role = models.CharField(
        max_length=30,
        blank=True
    )

    action = models.CharField(
        max_length=30,
        choices=Action.choices
    )

    previous_status = models.CharField(
        max_length=32,
        blank=True
    )

    new_status = models.CharField(
        max_length=32,
        blank=True
    )

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["application", "-created_at"]),
            models.Index(fields=["actor", "-created_at"]),
        ]

    def __str__(self):
        return (
            f"{self.application.application_id} | "
            f"{self.action} | {self.created_at}"
        )
