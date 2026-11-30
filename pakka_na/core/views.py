import json

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import BusinessProfile, FieldDefinition, PakkaRecord, PakkaRevision
from .services import (
    detect_double_pakka,
    extract_summary,
    get_field_suggestions,
    summary_as_text,
    unique_key,
)


PROFILE_SESSION_KEY = "pakka_profile_id"


def _profile(request):
    profile_id = request.session.get(PROFILE_SESSION_KEY)
    if not profile_id:
        return None
    return BusinessProfile.objects.filter(id=profile_id).first()


def enter_profile(request):
    if request.method == "POST":
        owner_name = request.POST.get("owner_name", "").strip()
        if not owner_name:
            messages.error(request, "Enter your name to continue.")
        else:
            profile = BusinessProfile.objects.filter(owner_name__exact=owner_name).first()
            if profile:
                request.session[PROFILE_SESSION_KEY] = profile.id
                request.session.pop("pending_owner_name", None)
                return redirect("home")
            request.session["pending_owner_name"] = owner_name
            request.session.pop(PROFILE_SESSION_KEY, None)
            return redirect("setup")
    return render(request, "core/enter_profile.html")


@require_POST
def switch_profile(request):
    request.session.pop(PROFILE_SESSION_KEY, None)
    request.session.pop("pending_owner_name", None)
    return redirect("enter_profile")


def setup(request):
    profile = _profile(request)
    if request.method == "GET" and profile:
        return redirect("home")

    pending_owner_name = request.session.get("pending_owner_name", "")
    if not pending_owner_name:
        return redirect("enter_profile")

    context = {
        "stage": "describe",
        "languages": BusinessProfile.LANGUAGE_CHOICES,
        "owner_name": pending_owner_name,
    }

    if request.method == "POST":
        action = request.POST.get("action")
        business_name = request.POST.get("business_name", "").strip()
        owner_name = pending_owner_name
        preferred_language = request.POST.get("preferred_language", "en-IN")
        profession_description = request.POST.get("profession_description", "").strip()

        if not business_name or not profession_description:
            messages.error(request, "Add the business name and describe the work.")
            context.update(request.POST.dict())
            return render(request, "core/setup.html", context)

        if action == "suggest":
            labels, suggestion_mode = get_field_suggestions(profession_description)
            context.update(
                {
                    "stage": "fields",
                    "business_name": business_name,
                    "owner_name": owner_name,
                    "preferred_language": preferred_language,
                    "profession_description": profession_description,
                    "suggestions": labels,
                    "suggestion_mode": suggestion_mode,
                }
            )
            return render(request, "core/setup.html", context)

        if action == "save":
            labels = [label.strip() for label in request.POST.getlist("field_label") if label.strip()]
            required_indexes = set(request.POST.getlist("required_field"))
            if not labels:
                messages.error(request, "Keep at least one Pakka Point.")
                return redirect("setup")

            profile = BusinessProfile.objects.create(
                business_name=business_name,
                owner_name=owner_name,
                preferred_language=preferred_language,
                profession_description=profession_description,
            )
            used = set()
            definitions = []
            for index, label in enumerate(labels[:12]):
                key = unique_key(label, used)
                used.add(key)
                definitions.append(
                    FieldDefinition(
                        profile=profile,
                        key=key,
                        label=label,
                        is_required=str(index) in required_indexes,
                        sort_order=index,
                        source="suggested",
                    )
                )
            FieldDefinition.objects.bulk_create(definitions)
            request.session[PROFILE_SESSION_KEY] = profile.id
            request.session.pop("pending_owner_name", None)
            messages.success(request, "Pakka Na? has learned your business.")
            return redirect("home")

    return render(request, "core/setup.html", context)


def home(request):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    return render(
        request,
        "core/home.html",
        {"profile": profile, "records": profile.pakkas.all()[:5]},
    )


def all_pakkas(request):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    query = request.GET.get("q", "").strip()
    records = profile.pakkas.all()
    if query:
        records = records.filter(
            Q(short_id__icontains=query)
            | Q(transcript__icontains=query)
            | Q(status__icontains=query)
        )
    return render(
        request,
        "core/all_pakkas.html",
        {"profile": profile, "records": records, "query": query},
    )


def edit_business(request):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    if request.method == "POST":
        business_name = request.POST.get("business_name", "").strip()
        profession_description = request.POST.get("profession_description", "").strip()
        if not business_name or not profession_description:
            messages.error(request, "Add the business name and describe the work.")
        else:
            profile.business_name = business_name
            profile.owner_name = request.POST.get("owner_name", "").strip()
            profile.preferred_language = request.POST.get("preferred_language", "en-IN")
            profile.profession_description = profession_description
            profile.save()
            messages.success(request, "Business profile updated.")
            return redirect("home")
    return render(
        request,
        "core/edit_business.html",
        {"profile": profile, "languages": BusinessProfile.LANGUAGE_CHOICES},
    )


def edit_fields(request):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    fields = list(profile.fields.all())
    if request.method == "POST":
        labels = [label.strip() for label in request.POST.getlist("field_label") if label.strip()]
        required_indexes = set(request.POST.getlist("required_field"))
        if not labels:
            messages.error(request, "Keep at least one Pakka Point.")
        else:
            used = set()
            definitions = []
            for index, label in enumerate(labels[:12]):
                key = unique_key(label, used)
                used.add(key)
                definitions.append(
                    FieldDefinition(
                        profile=profile,
                        key=key,
                        label=label,
                        is_required=str(index) in required_indexes,
                        sort_order=index,
                        source="owner",
                    )
                )
            with transaction.atomic():
                profile.fields.all().delete()
                FieldDefinition.objects.bulk_create(definitions)
                profile.template_version += 1
                profile.save(update_fields=["template_version", "updated_at"])
            messages.success(request, "Pakka Points updated for new conversations.")
            return redirect("home")
    return render(
        request,
        "core/edit_fields.html",
        {"profile": profile, "fields": fields},
    )


@require_POST
def new_pakka(request):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")

    current_id = request.POST.get("current_id")
    if current_id:
        current = PakkaRecord.objects.filter(id=current_id, profile=profile).first()
        if current:
            current.status = PakkaRecord.STATUS_SAVED
            current.save(update_fields=["status", "updated_at"])

    record = PakkaRecord.objects.create(profile=profile)
    return redirect("capture", record_id=record.id)


def capture(request, record_id):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    record = get_object_or_404(PakkaRecord, id=record_id, profile=profile)
    if record.status == PakkaRecord.STATUS_SAVED:
        return redirect("review", record_id=record.id)
    return render(request, "core/capture.html", {"profile": profile, "record": record})


@require_POST
def save_transcript(request, record_id):
    profile = _profile(request)
    if not profile:
        return JsonResponse({"error": "Choose a profile first"}, status=403)
    record = get_object_or_404(PakkaRecord, id=record_id, profile=profile)
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    transcript = str(payload.get("transcript", ""))[:50000].strip()
    record.transcript = transcript
    record.agreed_while_talking = bool(payload.get("agreed")) or detect_double_pakka(transcript)
    if record.status == PakkaRecord.STATUS_SAVED:
        record.edited_after_conversation = True
    else:
        record.status = PakkaRecord.STATUS_ACTIVE
    record.save()
    return JsonResponse(
        {
            "saved": True,
            "agreed": record.agreed_while_talking,
            "updated_at": record.updated_at.isoformat(),
        }
    )


def review(request, record_id):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    record = get_object_or_404(PakkaRecord, id=record_id, profile=profile)
    if record.status == PakkaRecord.STATUS_SAVED and record.summary:
        summary = record.summary
        extraction_mode = "saved"
    else:
        summary, extraction_mode = extract_summary(profile, record.transcript)
        record.summary = summary
    record.agreed_while_talking = record.agreed_while_talking or detect_double_pakka(record.transcript)
    if record.status != PakkaRecord.STATUS_SAVED:
        record.status = PakkaRecord.STATUS_REVIEWED
    record.last_reviewed_at = timezone.now()
    record.save()
    PakkaRevision.objects.update_or_create(
        record=record,
        version=record.revision,
        defaults={
            "transcript": record.transcript,
            "summary": record.summary,
            "agreed_while_talking": record.agreed_while_talking,
        },
    )

    rows = list(summary.values())
    missing = [item for item in rows if item["required"] and not item["value"]]
    context = {
        "profile": profile,
        "record": record,
        "rows": rows,
        "missing": missing,
        "captured_count": len([item for item in rows if item["value"]]),
        "summary_text": summary_as_text(record),
        "extraction_mode": extraction_mode,
    }
    return render(request, "core/review.html", context)


def edit_saved(request, record_id):
    profile = _profile(request)
    if not profile:
        return redirect("enter_profile")
    record = get_object_or_404(PakkaRecord, id=record_id, profile=profile)
    if request.method == "POST":
        updated = {}
        for key, item in record.summary.items():
            updated[key] = {
                **item,
                "value": request.POST.get(f"value_{key}", "").strip(),
            }
        record.revision += 1
        record.summary = updated
        record.edited_after_conversation = True
        record.status = PakkaRecord.STATUS_SAVED
        record.save()
        PakkaRevision.objects.create(
            record=record,
            version=record.revision,
            transcript=record.transcript,
            summary=record.summary,
            agreed_while_talking=record.agreed_while_talking,
        )
        messages.success(request, f"{record.short_id} corrected record saved.")
        return redirect("review", record_id=record.id)
    return render(
        request,
        "core/edit_saved.html",
        {"profile": profile, "record": record, "rows": list(record.summary.items())},
    )


def healthz(request):
    return JsonResponse({"status": "ok"})
