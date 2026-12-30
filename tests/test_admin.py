from datetime import datetime, timedelta, timezone

from django.contrib import admin
from django.contrib.admin.utils import lookup_field
from django.contrib.auth.models import User
from django.test import RequestFactory, SimpleTestCase

from django_twined.models import Question


class QuestionAdminTests(SimpleTestCase):
    def setUp(self):
        self.model_admin = admin.site._registry[Question]
        self.request = RequestFactory().get("/")
        self.request.user = User(is_active=True, is_staff=True, is_superuser=True)

    def test_duration_is_readonly_on_add_and_change_forms(self):
        question = Question()
        for obj in (None, question):
            with self.subTest(obj=obj):
                form = self.model_admin.get_form(self.request, obj)
                self.assertIn("duration", self.model_admin.get_readonly_fields(self.request, obj))
                self.assertIn("service_revision", form.base_fields)
                self.assertNotIn("duration", form.base_fields)

    def test_duration_display_value(self):
        asked = datetime(2024, 2, 6, tzinfo=timezone.utc)
        for delta, expected in (
            (None, None),
            (timedelta(0), 0),
            (timedelta(seconds=3), 3),
            (timedelta(days=2, seconds=3), 172803),
        ):
            with self.subTest(delta=delta):
                question = Question(asked=asked, answered=asked + delta if delta is not None else None)
                _, _, value = lookup_field("duration", question, self.model_admin)
                self.assertEqual(value, expected)
