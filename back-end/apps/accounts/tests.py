from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from apps.accounts.models import NationalAddress


class AccountsPhaseATest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='sara_grad',
            email='sara@example.com',
            password='StrongPassword123!'
        )

    def test_login_with_email_or_username(self):
        resp_email = self.client.post(reverse('accounts:login'), {
            'username': 'sara@example.com',
            'password': 'StrongPassword123!'
        })
        self.assertEqual(resp_email.status_code, 302)
        self.client.logout()

        resp_user = self.client.post(reverse('accounts:login'), {
            'username': 'sara_grad',
            'password': 'StrongPassword123!'
        })
        self.assertEqual(resp_user.status_code, 302)

    def test_login_blocks_external_open_redirect(self):
        resp = self.client.post(reverse('accounts:login') + '?next=https://evil.example.com', {
            'username': 'sara@example.com',
            'password': 'StrongPassword123!'
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp['Location'], reverse('accounts:profile'))

    def test_profile_add_address(self):
        self.client.force_login(self.user)
        resp = self.client.post(reverse('accounts:address_add'), {
            'full_name': 'سارة محمد',
            'phone': '0512345678',
            'city': 'الرياض',
            'district': 'النرجس',
            'street': 'شارع العليا',
            'national_address': 'RRRD2929',
            'details': 'مبنى 12',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(NationalAddress.objects.filter(user=self.user).count(), 1)
