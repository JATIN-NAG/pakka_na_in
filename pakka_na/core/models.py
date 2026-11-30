import uuid

from django.db import models


class BusinessProfile(models.Model):
    LANGUAGE_CHOICES = [
        ("en-IN", "English (India)"),
        ("kn-IN", "Kannada"),
        ("hi-IN", "Hindi"),
        ("ta-IN", "Tamil"),
        ("te-IN", "Telugu"),
        ("ml-IN", "Malayalam"),
    ]

    business_name = models.CharField(max_length=120)
    owner_name = models.CharField(max_length=120, blank=True)
    preferred_language = models.CharField(max_length=12, choices=LANGUAGE_CHOICES, default="en-IN")
    profession_description = models.TextField()
    template_version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.business_name


class FieldDefinition(models.Model):
    profile = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="fields")
    key = models.SlugField(max_length=80)
    label = models.CharField(max_length=100)
    is_required = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    source = models.CharField(max_length=20, default="suggested")

    class Meta:
        ordering = ["sort_order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["profile", "key"], name="unique_field_key_per_profile")
        ]

    def __str__(self):
        return self.label


class PakkaRecord(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_REVIEWED = "reviewed"
    STATUS_SAVED = "saved"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "In progress"),
        (STATUS_REVIEWED, "Reviewed"),
        (STATUS_SAVED, "Saved"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="pakkas")
    short_id = models.CharField(max_length=12, unique=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    transcript = models.TextField(blank=True)
    summary = models.JSONField(default=dict, blank=True)
    agreed_while_talking = models.BooleanField(default=False)
    edited_after_conversation = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)
    last_reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def save(self, *args, **kwargs):
        if not self.short_id:
            self.short_id = f"PK-{str(self.id).replace('-', '')[:6].upper()}"
        super().save(*args, **kwargs)

    @property
    def display_title(self):
        for key in ("customer", "customer_name", "work_agreed", "work"):
            item = self.summary.get(key, {}) if isinstance(self.summary, dict) else {}
            if isinstance(item, dict) and item.get("value"):
                return item["value"]
        return f"New Pakka · {self.created_at:%-I:%M %p}" if self.created_at else "New Pakka"

    def __str__(self):
        return self.short_id or str(self.id)


class PakkaRevision(models.Model):
    record = models.ForeignKey(PakkaRecord, on_delete=models.CASCADE, related_name="revisions")
    version = models.PositiveIntegerField()
    transcript = models.TextField(blank=True)
    summary = models.JSONField(default=dict)
    agreed_while_talking = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(fields=["record", "version"], name="unique_record_revision")
        ]

    def __str__(self):
        return f"{self.record.short_id} v{self.version}"
