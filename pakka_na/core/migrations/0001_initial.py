import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="BusinessProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("business_name", models.CharField(max_length=120)),
                ("owner_name", models.CharField(blank=True, max_length=120)),
                (
                    "preferred_language",
                    models.CharField(
                        choices=[
                            ("en-IN", "English (India)"),
                            ("kn-IN", "Kannada"),
                            ("hi-IN", "Hindi"),
                            ("ta-IN", "Tamil"),
                            ("te-IN", "Telugu"),
                            ("ml-IN", "Malayalam"),
                        ],
                        default="en-IN",
                        max_length=12,
                    ),
                ),
                ("profession_description", models.TextField()),
                ("template_version", models.PositiveIntegerField(default=1)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="FieldDefinition",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.SlugField(max_length=80)),
                ("label", models.CharField(max_length=100)),
                ("is_required", models.BooleanField(default=False)),
                ("sort_order", models.PositiveIntegerField(default=0)),
                ("source", models.CharField(default="suggested", max_length=20)),
                (
                    "profile",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="fields", to="core.businessprofile"),
                ),
            ],
            options={"ordering": ["sort_order", "id"]},
        ),
        migrations.CreateModel(
            name="PakkaRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("short_id", models.CharField(blank=True, max_length=12, unique=True)),
                (
                    "status",
                    models.CharField(
                        choices=[("active", "In progress"), ("reviewed", "Reviewed"), ("saved", "Saved")],
                        default="active",
                        max_length=12,
                    ),
                ),
                ("transcript", models.TextField(blank=True)),
                ("summary", models.JSONField(blank=True, default=dict)),
                ("agreed_while_talking", models.BooleanField(default=False)),
                ("edited_after_conversation", models.BooleanField(default=False)),
                ("revision", models.PositiveIntegerField(default=1)),
                ("last_reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "profile",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pakkas", to="core.businessprofile"),
                ),
            ],
            options={"ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="PakkaRevision",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("version", models.PositiveIntegerField()),
                ("transcript", models.TextField(blank=True)),
                ("summary", models.JSONField(default=dict)),
                ("agreed_while_talking", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "record",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="revisions", to="core.pakkarecord"),
                ),
            ],
            options={"ordering": ["-version"]},
        ),
        migrations.AddConstraint(
            model_name="fielddefinition",
            constraint=models.UniqueConstraint(fields=("profile", "key"), name="unique_field_key_per_profile"),
        ),
        migrations.AddConstraint(
            model_name="pakkarevision",
            constraint=models.UniqueConstraint(fields=("record", "version"), name="unique_record_revision"),
        ),
    ]
