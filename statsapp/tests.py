from django.test import TestCase
from rest_framework.test import APIClient
from .models import Dataset, Statistic, UserProfile
from .services import populate_dataset


class DatabaseApiTests(TestCase):
    def setUp(self):
        self.ds = Dataset.objects.create(name="Тест", count=10, seed=1, low=0, high=10)
        populate_dataset(self.ds)
        self.client = APIClient()

    def test_populate(self):
        self.assertEqual(self.ds.points.count(), 10)
        self.assertTrue(Statistic.objects.filter(dataset=self.ds).exists())

    def test_api_list_and_create(self):
        response = self.client.get("/api/datasets/")
        self.assertEqual(response.status_code, 200)
        payload = {"name": "API-набор", "count": 5, "seed": 3, "low": 0, "high": 20}
        response = self.client.post("/api/datasets/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        new_id = response.data["id"]
        ds = Dataset.objects.get(pk=new_id)
        self.assertEqual(ds.points.count(), 5)
        self.assertTrue(hasattr(ds, "statistic"))

    def test_api_update_and_delete(self):
        response = self.client.put(
            f"/api/datasets/{self.ds.pk}/",
            {"name": "Изменён", "count": 6, "seed": 2, "low": 0, "high": 5},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.ds.refresh_from_db()
        self.assertEqual(self.ds.name, "Изменён")
        self.assertEqual(self.ds.points.count(), 6)
        response = self.client.delete(f"/api/datasets/{self.ds.pk}/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Dataset.objects.filter(pk=self.ds.pk).exists())

    def test_api_validation(self):
        response = self.client.post(
            "/api/datasets/", {"name": "bad", "count": 1, "seed": 1}, format="json"
        )
        self.assertEqual(response.status_code, 400)


class WebInterfaceTests(TestCase):
    def setUp(self):
        self.ds = Dataset.objects.create(name="Утренняя", count=8, seed=1, low=0, high=10)
        populate_dataset(self.ds)

    def test_dashboard_and_filter(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Утренняя")
        response = self.client.get("/?q=Вечер")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Утренняя")

    def test_create_via_web(self):
        response = self.client.post("/datasets/new/", {
            "name": "Новый", "count": "5", "seed": "4", "low": "0", "high": "10",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Dataset.objects.filter(name="Новый").exists())

    def test_detail_and_delete(self):
        response = self.client.get(f"/datasets/{self.ds.pk}/")
        self.assertEqual(response.status_code, 200)
        response = self.client.post(f"/datasets/{self.ds.pk}/delete/")
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Dataset.objects.filter(pk=self.ds.pk).exists())

    def test_settings(self):
        response = self.client.post("/settings/", {"theme": "dark", "default_bins": "7"})
        self.assertEqual(response.status_code, 302)
        profile = UserProfile.objects.get(username="default")
        self.assertEqual(profile.theme, "dark")
        self.assertEqual(profile.default_bins, 7)
