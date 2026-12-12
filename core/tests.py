from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.db import IntegrityError,transaction

from .models import Task,Category
from .forms import TaskForm

User = get_user_model()

class CoreTestCase(TestCase):
    def create_user(self,identifier):
        return User.objects.create_user(**{User.USERNAME_FIELD:identifier},password='1234')

class CategoryModelTests(CoreTestCase):
    def test_category_unique_per_user(self):
        user = self.create_user('09125094175')
        Category.objects.create(user=user,name='برنامه نویسی')

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(user=user,name='برنامه نویسی')

class TaskFormTests(CoreTestCase):
    def setUp(self):
        self.user1 = self.create_user('09120000001')
        self.user2 = self.create_user('09120000002')

        self.category1 = Category.objects.create(user=self.user1,name='برنامه نویسی')
        self.category2 = Category.objects.create(user=self.user2,name='حسابداری')

    def test_form_only_shows_current_user_categories(self):
        form = TaskForm(user=self.user1)
        category_ids = list(form.fields['category'].queryset.values_list('id',flat=True))

        self.assertIn(self.category1.id,category_ids)
        self.assertNotIn(self.category2.id,category_ids)

    def test_form_rejects_another_users_category(self):
        form = TaskForm(data={'title':'یادگیری جنگو','priority':2,'category':self.category2.id},user=self.user1)
        self.assertFalse(form.is_valid())
        self.assertIn('category',form.errors)

class TaskListViewTests(CoreTestCase):

    def setUp(self):
        self.user1 = self.create_user('09120000001')
        self.user2 = self.create_user('09120000002')

        self.task1 = Task.objects.create(
            user=self.user1,
            title='یادگیری Django',
            priority=2
        )

        self.task2 = Task.objects.create(
            user=self.user2,
            title='یادگیری Python',
            priority=1
        )

    def test_user_sees_only_own_tasks(self):
        self.client.force_login(self.user1)

        response = self.client.get(
            reverse('tasks'),
            {'period': 'all'}
        )

        self.assertEqual(response.status_code, 200)

        tasks = list(response.context['tasks'])

        self.assertIn(self.task1, tasks)
        self.assertNotIn(self.task2, tasks)

    def test_anonymous_user_redirected_to_login(self):
        response = self.client.get(reverse('tasks'))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            reverse('login') + '?next=' + reverse('tasks')
        )


    def test_user_cannot_toggle_another_users_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('check_task', kwargs={'pk': self.task2.pk})
        )

        self.assertEqual(response.status_code, 404)

        self.task2.refresh_from_db()
        self.assertFalse(self.task2.status)


    def test_user_cannot_edit_another_users_task(self):
        self.client.force_login(self.user1)

        response = self.client.get(
            reverse('edit_task', kwargs={'pk': self.task2.pk})
        )

        self.assertEqual(response.status_code, 404)


    def test_user_cannot_delete_another_users_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('delete_task', kwargs={'pk': self.task2.pk})
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task2.pk).exists())

    def test_user_can_create_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('tasks'),
            {
                'title': 'یادگیری تست نویسی',
                'priority': 3,
            }
        )

        self.assertEqual(response.status_code, 302)

        task = Task.objects.get(title='یادگیری تست نویسی')

        self.assertEqual(task.user, self.user1)
        self.assertEqual(task.priority, 3)

    def test_user_can_toggle_own_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('check_task', kwargs={'pk': self.task1.pk})
        )

        self.assertEqual(response.status_code, 302)

        self.task1.refresh_from_db()

        self.assertTrue(self.task1.status)
        self.assertIsNotNone(self.task1.completed_at)

    def test_user_can_edit_own_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('edit_task', kwargs={'pk': self.task1.pk}),
            {
                'title': 'یادگیری پیشرفته Django',
                'priority': 3,
            }
        )

        self.assertEqual(response.status_code, 302)

        self.task1.refresh_from_db()

        self.assertEqual(
            self.task1.title,
            'یادگیری پیشرفته Django'
        )

        self.assertEqual(self.task1.priority, 3)

    def test_user_can_delete_own_task(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('delete_task', kwargs={'pk': self.task1.pk})
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Task.objects.filter(pk=self.task1.pk).exists()
        )

class CategoryViewTests(CoreTestCase):

    def setUp(self):
        self.user1 = self.create_user('09120000001')
        self.user2 = self.create_user('09120000002')

        self.category = Category.objects.create(
            user=self.user2,
            name='حسابداری'
        )

    def test_user_cannot_edit_another_users_category(self):
        self.client.force_login(self.user1)

        response = self.client.get(
            reverse(
                'category_edit',
                kwargs={'pk': self.category.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_another_users_category(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse(
                'category_delete',
                kwargs={'pk': self.category.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Category.objects.filter(pk=self.category.pk).exists()
        )
    def test_user_can_edit_own_category(self):
        category = Category.objects.create(
            user=self.user1,
            name='برنامه نویسی'
        )

        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('category_edit', kwargs={'pk': category.pk}),
            {
                'name': 'برنامه نویسی پیشرفته'
            }
        )

        self.assertEqual(response.status_code, 302)

        category.refresh_from_db()

        self.assertEqual(
            category.name,
            'برنامه نویسی پیشرفته'
        )

    def test_user_can_delete_own_category(self):
        category = Category.objects.create(
            user=self.user1,
            name='برنامه نویسی'
        )

        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('category_delete', kwargs={'pk': category.pk})
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Category.objects.filter(pk=category.pk).exists()
        )
