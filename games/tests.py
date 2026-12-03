from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Developer


class DeveloperAPITests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_authenticate(user=user)
        self.developer = Developer.objects.create(
            name="Existing Studio",
            country="Poland",
            founded_year=2002,
        )
        self.list_url = reverse("developer-list")
        self.detail_url = reverse("developer-detail", args=[self.developer.pk])

    def test_list_and_retrieve_developers(self):
        list_response = self.client.get(self.list_url)
        detail_response = self.client.get(self.detail_url)

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.data["results"][0]["name"], "Existing Studio")
        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.data["name"], "Existing Studio")

    def test_create_developer(self):
        response = self.client.post(
            self.list_url,
            {
                "name": "CD Projekt Red",
                "country": "Poland",
                "founded_year": 2002,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["name"], "CD Projekt Red")

    def test_put_and_patch_developer(self):
        put_response = self.client.put(
            self.detail_url,
            {
                "name": "Updated Studio",
                "country": "Germany",
                "founded_year": 1995,
            },
            format="json",
        )
        patch_response = self.client.patch(
            self.detail_url,
            {"country": "Poland"},
            format="json",
        )

        self.assertEqual(put_response.status_code, 200)
        self.assertEqual(patch_response.status_code, 200)
        self.assertEqual(patch_response.data["name"], "Updated Studio")
        self.assertEqual(patch_response.data["country"], "Poland")

    def test_invalid_name_and_founded_year(self):
        empty_name_response = self.client.post(
            self.list_url,
            {"name": "   ", "country": "Poland", "founded_year": 2002},
            format="json",
        )
        old_year_response = self.client.post(
            self.list_url,
            {"name": "Old Studio", "country": "Poland", "founded_year": 1800},
            format="json",
        )

        self.assertEqual(empty_name_response.status_code, 400)
        self.assertEqual(old_year_response.status_code, 400)

    def test_year_boundaries_and_delete_developer(self):
        oldest_year_response = self.client.post(
            self.list_url,
            {"name": "Founded in 1900", "founded_year": 1900},
            format="json",
        )
        current_year_response = self.client.post(
            self.list_url,
            {"name": "Founded this year", "founded_year": timezone.localdate().year},
            format="json",
        )
        delete_response = self.client.delete(self.detail_url)

        self.assertEqual(oldest_year_response.status_code, 201)
        self.assertEqual(current_year_response.status_code, 201)
        self.assertEqual(delete_response.status_code, 204)
        self.assertFalse(Developer.objects.filter(pk=self.developer.pk).exists())
