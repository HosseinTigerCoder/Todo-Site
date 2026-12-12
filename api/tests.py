from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from core.models import Category, Task

User = get_user_model()


class APITestBase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone="09123456789",
            fullname="Test User",
            email="test@example.com",
            password="StrongPass123!",
        )
        self.other_user = User.objects.create_user(
            phone="09987654321",
            fullname="Other User",
            email="other@example.com",
            password="StrongPass123!",
        )
        self.client.force_authenticate(user=self.user)


class RegisterAPITests(APITestCase):
    def test_register_user_successfully(self):
        response = self.client.post(
            reverse("register"),
            {
                "phone": "09111111111",
                "fullname": "New User",
                "email": "new@example.com",
                "password": "StrongPass123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(phone="09111111111").exists())

    def test_register_rejects_duplicate_phone(self):
        User.objects.create_user(
            phone="09111111111",
            fullname="Existing",
            password="StrongPass123!",
        )
        response = self.client.post(
            reverse("register"),
            {
                "phone": "09111111111",
                "fullname": "Duplicate",
                "password": "StrongPass123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_rejects_weak_password(self):
        response = self.client.post(
            reverse("register"),
            {
                "phone": "09111111111",
                "fullname": "New User",
                "password": "123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TaskAPITests(APITestBase):
    def setUp(self):
        super().setUp()
        self.category = Category.objects.create(user=self.user, name="Work")
        self.other_category = Category.objects.create(user=self.other_user, name="Private")
        self.own_task = Task.objects.create(
            user=self.user, title="My task", priority=3, category=self.category
        )
        self.other_task = Task.objects.create(
            user=self.other_user, title="Other task", priority=1
        )
        self.list_url = reverse("task-list")

    def test_list_returns_only_current_users_tasks(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Pagination wraps the collection in a results key.
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], self.own_task.id)

    def test_create_task_assigns_current_user(self):
        response = self.client.post(
            self.list_url,
            {"title": "New task", "priority": 2, "category": self.category.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        task = Task.objects.get(title="New task")
        self.assertEqual(task.user, self.user)

    def test_create_rejects_another_users_category(self):
        response = self.client.post(
            self.list_url,
            {"title": "Bad task", "category": self.other_category.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_retrieve_another_users_task(self):
        response = self.client.get(reverse("task-detail", kwargs={"pk": self.other_task.pk}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_cannot_update_another_users_task(self):
        response = self.client.patch(
            reverse("task-detail", kwargs={"pk": self.other_task.pk}),
            {"title": "Hijacked"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_update_own_task(self):
        response = self.client.patch(
            reverse("task-detail", kwargs={"pk": self.own_task.pk}),
            {"status": True},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.own_task.refresh_from_db()
        self.assertTrue(self.own_task.status)
        self.assertIsNotNone(self.own_task.completed_at)

    def test_user_can_delete_own_task(self):
        response = self.client.delete(reverse("task-detail", kwargs={"pk": self.own_task.pk}))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(pk=self.own_task.pk).exists())

    def test_filter_by_priority(self):
        response = self.client.get(self.list_url, {"priority": 3})
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], self.own_task.id)

    def test_search_by_title(self):
        response = self.client.get(self.list_url, {"search": "My task"})
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], self.own_task.id)

    def test_anonymous_user_cannot_access_tasks(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class CategoryAPITests(APITestBase):
    def setUp(self):
        super().setUp()
        self.category = Category.objects.create(user=self.user, name="Work")
        self.other_category = Category.objects.create(user=self.other_user, name="Private")
        self.list_url = reverse("category-list")

    def test_list_returns_only_own_categories(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], self.category.id)

    def test_create_category(self):
        response = self.client.post(self.list_url, {"name": "Study"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Category.objects.filter(user=self.user, name="Study").exists())

    def test_duplicate_category_is_rejected(self):
        response = self.client.post(self.list_url, {"name": "Work"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_access_other_users_category(self):
        response = self.client.get(
            reverse("category-detail", kwargs={"pk": self.other_category.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_delete_own_category(self):
        response = self.client.delete(
            reverse("category-detail", kwargs={"pk": self.category.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Category.objects.filter(pk=self.category.pk).exists())
