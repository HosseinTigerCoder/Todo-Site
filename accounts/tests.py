from django.test import TestCase
from django.contrib.auth import get_user_model
from .forms import Signup_Form
from django.urls import reverse
from django.core import mail
from .models import PasswordToken

User = get_user_model()


class UserManagerTests(TestCase):

    def test_create_user(self):
        user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='123456'
        )

        self.assertEqual(user.phone, '09123456789')
        self.assertEqual(user.fullname, 'Ali')
        self.assertTrue(user.is_active)

    def test_user_password_is_hashed(self):
        user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='123456'
        )

        self.assertNotEqual(user.password, '123456')
        self.assertTrue(user.check_password('123456'))

    def test_create_user_without_phone_raises_error(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                phone='',
                fullname='Ali',
                password='123456'
            )

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            phone='09123456789',
            fullname='Admin',
            password='123456'
        )

        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_active)

class SignupFormTests(TestCase):

    def test_valid_signup_form(self):
        form = Signup_Form(data={
            'phone': '09123456789',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '123456',
        })

        self.assertTrue(form.is_valid())

        user = form.save()

        self.assertEqual(user.phone, '09123456789')
        self.assertTrue(user.check_password('123456'))

    def test_signup_form_rejects_different_passwords(self):
        form = Signup_Form(data={
            'phone': '09123456789',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '654321',
        })

        self.assertFalse(form.is_valid())

    def test_signup_form_rejects_invalid_phone(self):
        form = Signup_Form(data={
            'phone': '12345',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '123456',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

    def test_signup_form_rejects_duplicate_phone(self):
        User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='123456'
        )

        form = Signup_Form(data={
            'phone': '09123456789',
            'fullname': 'Reza',
            'password': '123456',
            'confirm_password': '123456',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)

class SignupViewTests(TestCase):

    def test_signup_page_loads(self):
        response = self.client.get(reverse('signup'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'signup.html')

    def test_user_can_signup(self):
        response = self.client.post(reverse('signup'), {
            'phone': '09123456789',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '123456',
        })

        self.assertRedirects(response, reverse('login'))
        self.assertTrue(
            User.objects.filter(phone='09123456789').exists()
        )

    def test_invalid_signup_does_not_create_user(self):
        response = self.client.post(reverse('signup'), {
            'phone': '09123456789',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '654321',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(phone='09123456789').exists()
        )

    def test_invalid_signup_shows_form_errors(self):
        response = self.client.post(reverse('signup'), {
            'phone': '09123456789',
            'fullname': 'Ali',
            'password': '123456',
            'confirm_password': '654321',
        })

        self.assertTrue(response.context['form'].errors)


class LoginLogoutTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='123456'
        )

    def test_user_can_login(self):
        response = self.client.post(reverse('login'), {
            'phone-number': '09123456789',
            'password': '123456',
        })

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(
            '_auth_user_id' in self.client.session
        )

    def test_user_cannot_login_with_wrong_password(self):
        response = self.client.post(reverse('login'), {
            'phone-number': '09123456789',
            'password': 'wrong-password',
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_user_can_logout(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ChangePasswordTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='old-password'
        )

    def test_user_can_change_password(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('change_password'), {
            'current_password': 'old-password',
            'new_password': 'new-password',
            'confirm_password': 'new-password',
        })

        self.assertRedirects(
            response,
            reverse('change_password_done')
        )

        self.user.refresh_from_db()

        self.assertTrue(self.user.check_password('new-password'))
        self.assertFalse(self.user.check_password('old-password'))

    def test_wrong_current_password(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('change_password'), {
            'current_password': 'wrong-password',
            'new_password': 'new-password',
            'confirm_password': 'new-password',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'رمز عبور فعلی اشتباه است.')

    def test_different_new_passwords(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('change_password'), {
            'current_password': 'old-password',
            'new_password': 'new-password',
            'confirm_password': 'different-password',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'رمز عبور با تکرار آن مطابقت ندارد.')

    def test_anonymous_user_cannot_change_password(self):
        response = self.client.post(reverse('change_password'), {
            'current_password': 'old-password',
            'new_password': 'new-password',
            'confirm_password': 'new-password',
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            reverse('login') + '?next=' + reverse('change_password')
        )

class PasswordResetEmailTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='old-password',
            email='ali@example.com'
        )

    def test_reset_email_is_sent(self):
        response = self.client.post(reverse('reset_email_sent'), {
            'email': 'ali@example.com'
        })

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'password_reset_email_sent.html'
        )

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(
            mail.outbox[0].to,
            ['ali@example.com']
        )

        self.assertTrue(
            PasswordToken.objects.filter(user=self.user).exists()
        )

    def test_reset_email_for_unknown_user(self):
        response = self.client.post(reverse('reset_email_sent'), {
            'email': 'unknown@example.com'
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'کاربر یافت نشد.')

        self.assertEqual(len(mail.outbox), 0)

    def test_reset_email_page_loads(self):
        response = self.client.get(reverse('reset_email_sent'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'reset_password_email.html'
        )

class PasswordResetTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            phone='09123456789',
            fullname='Ali',
            password='old-password',
            email='ali@example.com'
        )

        self.token = PasswordToken.objects.create(
            user=self.user,
            token='test-reset-token'
        )

    def test_reset_page_loads_with_valid_token(self):
        response = self.client.get(
            reverse(
                'reset_password_form',
                kwargs={'token': self.token.token}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'reset-form.html')

    def test_reset_password_with_mismatched_passwords(self):
        response = self.client.post(
            reverse(
                'reset_password_form',
                kwargs={'token': self.token.token}
            ),
            {
                'password1': 'new-password-123',
                'password2': 'different-password-456'
            }
        )

        self.user.refresh_from_db()

        self.assertTrue(self.user.check_password('old-password'))
        self.assertFalse(self.user.check_password('new-password-123'))

        self.assertTrue(
            PasswordToken.objects.filter(token=self.token.token).exists()
        )

    def test_reset_password_successfully(self):
        response = self.client.post(
            reverse(
                'reset_password_form',
                kwargs={'token': self.token.token}
            ),
            {
                'password1': 'new-password-123',
                'password2': 'new-password-123'
            }
        )

        self.user.refresh_from_db()

        self.assertTrue(self.user.check_password('new-password-123'))
        self.assertFalse(self.user.check_password('old-password'))

        self.assertFalse(
            PasswordToken.objects.filter(token=self.token.token).exists()
        )

    def test_reset_password_with_invalid_token(self):
        response = self.client.get(
            reverse(
                'reset_password_form',
                kwargs={'token': 'invalid-token'}
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_used_token_cannot_be_reused(self):
        self.client.post(
            reverse(
                'reset_password_form',
                kwargs={'token': self.token.token}
            ),
            {
                'password1': 'new-password-123',
                'password2': 'new-password-123'
            }
        )

        response = self.client.get(
            reverse(
                'reset_password_form',
                kwargs={'token': self.token.token}
            )
        )

        self.assertEqual(response.status_code, 404)