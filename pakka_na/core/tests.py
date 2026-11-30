import json

from django.test import TestCase
from django.urls import reverse

from .models import BusinessProfile, FieldDefinition, PakkaRecord
from .services import detect_double_pakka, extract_summary


class PakkaServiceTests(TestCase):
    def test_double_pakka_detects_closing_exchange(self):
        transcript = "The blouse will be ready Sunday. Pakka na? Yes, pakka."
        self.assertTrue(detect_double_pakka(transcript))

    def test_single_pakka_does_not_set_tag(self):
        self.assertFalse(detect_double_pakka("The price is pakka at 650 rupees."))


class PakkaFlowTests(TestCase):
    def setUp(self):
        self.profile = BusinessProfile.objects.create(
            business_name="Shambu Jewellers",
            owner_name="Shambu",
            preferred_language="en-IN",
            profession_description="Jewellery repairs, resizing and polishing",
        )
        FieldDefinition.objects.create(
            profile=self.profile,
            key="customer",
            label="Customer",
            is_required=False,
            sort_order=0,
        )
        FieldDefinition.objects.create(
            profile=self.profile,
            key="work_agreed",
            label="Work agreed",
            is_required=True,
            sort_order=1,
        )
        FieldDefinition.objects.create(
            profile=self.profile,
            key="advance",
            label="Advance",
            is_required=True,
            sort_order=2,
        )
        session = self.client.session
        session["pakka_profile_id"] = self.profile.id
        session.save()

    def test_exact_name_entry_scopes_the_session(self):
        other = BusinessProfile.objects.create(
            business_name="Ravi Repairs",
            owner_name="Ravi",
            profession_description="Appliance repair",
        )
        response = self.client.post(reverse("enter_profile"), {"owner_name": "Ravi"})
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(self.client.session["pakka_profile_id"], other.id)

        self.client.post(reverse("switch_profile"))
        response = self.client.post(reverse("enter_profile"), {"owner_name": "ravi"})
        self.assertRedirects(response, reverse("setup"))
        self.assertEqual(self.client.session["pending_owner_name"], "ravi")

    def test_new_owner_setup_keeps_existing_profiles(self):
        self.client.post(reverse("switch_profile"))
        self.client.post(reverse("enter_profile"), {"owner_name": "Nisha"})
        response = self.client.post(
            reverse("setup"),
            {
                "action": "save",
                "business_name": "Nisha Repairs",
                "preferred_language": "en-IN",
                "profession_description": "I repair small appliances and record delivery dates.",
                "field_label": ["Customer", "Item", "Delivery"],
                "required_field": ["1", "2"],
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(BusinessProfile.objects.count(), 2)
        nisha = BusinessProfile.objects.get(owner_name="Nisha")
        self.assertEqual(self.client.session["pakka_profile_id"], nisha.id)

    def test_new_pakka_and_review_flow(self):
        response = self.client.post(reverse("new_pakka"))
        self.assertEqual(response.status_code, 302)
        record = PakkaRecord.objects.get()

        transcript = (
            "Customer name is Meena. Repair the broken clasp on the gold chain and polish it. "
            "Pakka na? Pakka."
        )
        save_response = self.client.post(
            reverse("save_transcript", args=[record.id]),
            data=json.dumps({"transcript": transcript}),
            content_type="application/json",
        )
        self.assertEqual(save_response.status_code, 200)
        record.refresh_from_db()
        self.assertTrue(record.agreed_while_talking)

        review_response = self.client.get(reverse("review", args=[record.id]))
        self.assertContains(review_response, "Agreed while talking")
        self.assertContains(review_response, "Still missing")
        self.assertContains(review_response, "Advance")
        self.assertContains(review_response, "Not mentioned")
        record.refresh_from_db()
        self.assertEqual(record.summary["customer"]["value"], "Meena")

    def test_new_pakka_saves_previous_record(self):
        first = PakkaRecord.objects.create(profile=self.profile, transcript="A conversation")
        self.client.post(reverse("new_pakka"), {"current_id": str(first.id)})
        first.refresh_from_db()
        self.assertEqual(first.status, PakkaRecord.STATUS_SAVED)

    def test_profile_menu_and_all_pakkas_are_available(self):
        record = PakkaRecord.objects.create(
            profile=self.profile,
            transcript="Customer name is Asha",
            status=PakkaRecord.STATUS_SAVED,
        )
        home_response = self.client.get(reverse("home"))
        self.assertContains(home_response, "Talk business. Make it Pakka.")
        self.assertContains(home_response, "Say it. Count on it.")
        self.assertContains(home_response, "Dark mode")
        self.assertContains(home_response, "Home")
        self.assertContains(home_response, "All Pakkas")
        self.assertContains(home_response, "Edit business profile")
        self.assertContains(home_response, "Edit Pakka Points")
        self.assertNotContains(home_response, "Jewellery repair demo")
        self.assertNotContains(home_response, 'class="demo-tag"')
        self.assertNotContains(home_response, "Version 1")

        list_response = self.client.get(reverse("all_pakkas"), {"q": record.short_id})
        self.assertContains(list_response, record.short_id)

    def test_business_and_field_settings_can_be_updated(self):
        response = self.client.post(
            reverse("edit_business"),
            {
                "business_name": "Shambu Custom Works",
                "owner_name": "Shambu",
                "preferred_language": "kn-IN",
                "profession_description": "Jewellery repair, resizing and polishing",
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.business_name, "Shambu Custom Works")
        self.assertEqual(self.profile.preferred_language, "kn-IN")

        response = self.client.post(
            reverse("edit_fields"),
            {
                "field_label": ["Customer", "Item", "Repair requested", "Delivery"],
                "required_field": ["1", "2"],
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.template_version, 2)
        self.assertTrue(self.profile.fields.get(label="Item").is_required)


class JewelleryRepairExampleTests(TestCase):
    def test_jewellery_item_repair_example_extracts_core_details(self):
        profile = BusinessProfile.objects.create(
            business_name="Asha Jewellers",
            owner_name="Ravi",
            preferred_language="en-IN",
            profession_description="Jewellery repairs, resizing and polishing",
        )
        for index, label in enumerate(
            ["Customer", "Item", "Repair requested", "Price", "Advance", "Delivery"]
        ):
            FieldDefinition.objects.create(
                profile=profile,
                key=label.lower().replace(" ", "_"),
                label=label,
                is_required=True,
                sort_order=index,
            )
        transcript = (
            "Customer name is Asha. Repair the broken clasp on her gold chain and polish it. "
            "Total is 1,200 rupees. Advance is 500 rupees. Collection is Saturday evening. "
            "Pakka na? Pakka."
        )
        summary, mode = extract_summary(profile, transcript)
        self.assertEqual(mode, "rules")
        self.assertEqual(summary["customer"]["value"], "Asha")
        self.assertEqual(summary["item"]["value"], "chain")
        self.assertIn("broken clasp", summary["repair_requested"]["value"])
        self.assertEqual(summary["price"]["value"], "1,200")
        self.assertEqual(summary["advance"]["value"], "500")
        self.assertIn("Saturday evening", summary["delivery"]["value"])
