"""
Name(s) Surname(s) : Ayhan Yakan, Mustafa Ege Türker, Nazife Kaya
Student No(s)#     : 241805017, 241805034, 241805082
General Comments   : End-to-end checks for the four Sprint 2 stories, using the real seed command.
"""

from datetime import date
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.db import OperationalError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Block, DuesCharge, Person, ResidentialSite, Unit


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class Sprint2WebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.manager = Person.objects.get(user__username="deniz")
        cls.resident = Person.objects.get(user__username="ayse")
        cls.dec = date(2026, 12, 1)
        cls.other_site = ResidentialSite.objects.create(site_name="Other", address="Other city")
        b = Block.objects.create(site=cls.other_site, block_label="K")
        cls.other_unit = Unit.objects.create(block=b, unit_number=1, floor_number=0)

    def setUp(self):
        self.client.force_login(self.manager.user)
        self.data = dict(billing_period="2026-12", amount="1000.00",
                         due_date="2026-12-31", include_vacant="on")
        self.charges = DuesCharge.objects.filter(billing_period=self.dec)

    def preview(self, **changes):
        return self.client.post(reverse("bulk_charges"), self.data | changes)

    def confirm(self, preview):
        return self.client.post(reverse("bulk_charges"), {"token": preview.context["token"]}, follow=True)

    def test_us14_preview_does_not_write_and_confirmation_is_idempotent(self):
        self.assertContains(self.client.get(reverse("bulk_charges")), 'checked')
        preview = self.preview(amount="810.50")
        self.assertContains(preview, "A-12")
        self.assertEqual(self.charges.count(), 1)
        result = self.confirm(preview)
        self.assertContains(result, "Created 59")
        self.assertContains(result, "A-12")
        self.assertEqual(self.charges.count(), 60)
        self.assertEqual(self.charges.filter(amount="810.50").count(), 59)
        self.assertFalse(self.charges.filter(unit=self.other_unit).exists())
        self.assertContains(self.confirm(self.preview()), "Created 0")
        self.assertEqual(self.charges.count(), 60)

    def test_us14_occupied_only_and_resident_can_read_new_charge(self):
        self.data.pop("include_vacant")
        result = self.confirm(self.preview(amount="812.34"))
        self.assertContains(result, "Created 2")
        self.assertEqual(self.charges.count(), 3)
        self.client.force_login(Person.objects.get(user__username="mehmet").user)
        self.assertContains(self.client.get(reverse("my_home")), "812.34")

    def test_us14_invalid_fee_month_or_token_is_rejected(self):
        for changes in ({"amount": "0"}, {"amount": "-1"}, {"amount": "1.234"},
                        {"billing_period": "2026-99"}, {"due_date": "invalid"}):
            self.assertTrue(self.preview(**changes).context["form"].errors)
        preview = self.preview()
        self.assertEqual(self.client.post(reverse("bulk_charges"),
                         {"token": preview.context["token"] + "x"}).status_code, 400)
        self.assertEqual(self.charges.count(), 1)

    def test_us14_stale_preview_requires_a_new_confirmation(self):
        preview = self.preview()
        unit = Unit.objects.get(block__block_label="B", unit_number=5)
        DuesCharge.objects.create(unit=unit, billing_period=self.dec, amount=200, due_date=self.dec)
        self.assertContains(self.confirm(preview), "Preview changed", status_code=409)
        self.assertEqual(self.charges.count(), 2)

    def test_us19_two_payments_one_charge_and_other_sites_are_excluded(self):
        DuesCharge.objects.create(unit=self.other_unit, billing_period=date(2026, 11, 1),
                                  amount=900, due_date=self.dec)
        page = self.client.get(reverse("overview"), {"period": "2026-11"})
        summary = page.context["summary"]
        self.assertEqual(summary.charged, Decimal("3000.00"))
        self.assertEqual(summary.collected, Decimal("1300.00"))
        self.assertEqual(summary.outstanding, Decimal("1700.00"))
        self.assertEqual(page.context["open_requests"], 2)
        for total in ["3000.00", "1300.00", "1700.00"]:
            self.assertContains(page, total)

    def test_us19_empty_period_and_invalid_input(self):
        page = self.client.get(reverse("overview"), {"period": "2030-01"})
        self.assertContains(page, "TRY 0.00", count=3)
        self.assertEqual(self.client.get(reverse("overview"), {"period": "bogus"}).status_code, 400)

    def test_us09_contact_only_validation_and_identity(self):
        url = reverse("edit_contact", args=[self.resident.pk])
        self.assertContains(self.client.get(url), "Ayşe Kaya")
        self.client.post(url, {"telephone": "999", "email": "broken"})
        saved = Person.objects.get(pk=self.resident.pk)
        self.assertEqual(saved.telephone, self.resident.telephone)
        self.assertEqual(saved.email, self.resident.email)
        response = self.client.post(url, {"telephone": "123", "email": "new@example.com",
                                          "full_name": "Wrong", "user": self.manager.user_id})
        self.assertRedirects(response, reverse("people"))
        saved.refresh_from_db()
        self.assertEqual((saved.full_name, saved.user_id), ("Ayşe Kaya", self.resident.user_id))
        self.assertEqual((saved.telephone, saved.email), ("123", "new@example.com"))
        self.assertEqual(saved.active_residencies().count(), 1)

    def test_us09_invalid_contacts_preserve_both_fields(self):
        url = reverse("edit_contact", args=[self.resident.pk])
        before = (self.resident.telephone, self.resident.email)
        for email in ("bad@example..com", "bad@-example.com", "bad@example-.com",
                      "bad@exam_ple.com", "bad@example.c", "bad@example.123", "bad@example.com.",
                      "bad@" + "a" * 64 + ".com", "bad@@example.com", "a..b@example.com",
                      ".bad@example.com", "bad.@example.com", "two words@example.com",
                      "bad@[256.0.0.1]", "bad@[01.2.3.4]", "bad@[1::2::3]", "bad@[hostname]",
                      "a" * 243 + "@example.com"):
            with self.subTest(email=email):
                response = self.client.post(url, {"telephone": "999", "email": email})
                self.assertEqual(response.status_code, 200)
                self.assertIn("email", response.context["form"].errors)
                self.resident.refresh_from_db()
                self.assertEqual((self.resident.telephone, self.resident.email), before)
        response = self.client.post(url, {"telephone": "9" * 31, "email": "valid@example.com"})
        self.assertIn("telephone", response.context["form"].errors)
        self.resident.refresh_from_db()
        self.assertEqual((self.resident.telephone, self.resident.email), before)

    def test_us09_valid_contacts_are_trimmed_and_may_be_cleared(self):
        url = reverse("edit_contact", args=[self.resident.pk])
        for email in ("ayse.kaya+dues@sub-site.example.org", "A_B@example.test",
                      "ayse@örnek.tr", "ayse@localhost", "ayse@[127.0.0.1]", "ayse@[::1]",
                      '"a@b"@example.org', "a" * 242 + "@example.com", ""):
            with self.subTest(email=email):
                response = self.client.post(url, {"telephone": " 456 ", "email": f" \u00a0{email}\u00a0 "})
                self.assertRedirects(response, reverse("people"))
                self.resident.refresh_from_db()
                self.assertEqual((self.resident.telephone, self.resident.email), ("456", email))

    def test_us09_foreign_person_cannot_be_edited(self):
        target = Person.objects.create(full_name="Outside")
        target.residencies.create(unit=self.other_unit, start_date=self.dec)
        url = reverse("edit_contact", args=[target.pk])
        self.assertEqual(self.client.post(url, {"telephone": "999"}).status_code, 404)
        self.assertNotContains(self.client.get(reverse("people")), "Outside")

    def test_us09_us14_us19_manager_only_for_both_read_and_write(self):
        for username in ("ayse", "canan"):
            self.client.force_login(Person.objects.get(user__username=username).user)
            for url in (reverse("bulk_charges"), reverse("edit_contact", args=[self.resident.pk]),
                        reverse("overview")):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, self.data).status_code, 403)

    def test_us27_anonymous_probe_is_versioned_and_private(self):
        self.client.logout()
        result = self.client.get(reverse("health"))
        self.assertEqual(result.json(), {"status": "ok", "release": "sprint2"})
        self.assertEqual(self.client.post(reverse("health")).status_code, 405)
        self.assertContains(self.client.get(reverse("login")), "Site Yönetim")

    def test_us27_unavailable_database_fails_closed(self):
        with patch("complex.views.ResidentialSite.objects.exists", side_effect=OperationalError("private")):
            response = self.client.get(reverse("health"))
            self.assertEqual(response.status_code, 503)
            self.assertNotIn(b"private", response.content)

    def test_us19_dashboard_queries_do_not_scale_per_late_invoice(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        preview = self.preview(due_date="2026-01-01")
        self.confirm(preview)
        with CaptureQueriesContext(connection) as captured:
            page = self.client.get(reverse("overview"), {"period": "2026-12"})
        self.assertContains(page, "TRY 60000.00")
        self.assertLess(len(captured), 25, "The dashboard should prefetch receipts across the site.")

    def test_us14_expired_preview_and_database_error_cannot_bill_a_subset(self):
        from time import time
        from django.db import IntegrityError

        with patch("django.core.signing.time.time", return_value=time() - 960):
            expired = self.preview().context["token"]
        response = self.client.post(reverse("bulk_charges"), {"token": expired})
        token = self.preview().context["token"]
        self.assertEqual(response.status_code, 400)

        def fail_after_first_write(rows):
            rows[0].save()
            raise IntegrityError("Concurrent update")

        with patch("complex.billing.DuesCharge.objects.bulk_create", side_effect=fail_after_first_write):
            response = self.client.post(reverse("bulk_charges"), {"token": token})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.charges.count(), 1)
