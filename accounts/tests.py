from django.contrib.auth import get_user_model
from django.test import TestCase

from accounts.forms import RegisterForm

UserModel = get_user_model()
class UserSetupTest(TestCase):
    def test_new_user_gets_profile_and_members_group(self):
        user = UserModel.objects.create_user('ivan', 'ivan@test.com', 'StrongPass123!')

        self.assertTrue(hasattr(user, 'profile'))
        self.assertTrue(user.groups.filter(name='Members').exists())

    def test_register_form_rejects_duplicate_email(self):
        UserModel.objects.create_user('ivan', 'ivan@test.com', 'StrongPass123!')
        form = RegisterForm(data={
            'username': 'ivan2',
            'email': 'IVAN@test.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


    def test_login_is_locked_after_five_wrong_passwords(self):
        from django.urls import reverse

        UserModel.objects.create_user('ivan', 'ivan@test.com', 'StrongPass123!')
        for _ in range(5):
            self.client.post(reverse('login'), {'username': 'ivan', 'password': 'wrong'})
        response = self.client.post(reverse('login'), {'username': 'ivan', 'password': 'StrongPass123!'})

        self.assertEqual(response.status_code, 429)
        self.assertContains(response, 'Too many failed logins', status_code=429)
