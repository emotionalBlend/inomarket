from django.test import TestCase
from django.urls import reverse
from main.models import User, Order


def make_user(email='user@example.com', first_name='Анна', last_name='Смирнова', password='TestPass123!'):
    return User.objects.create_user(
        username=email.split('@')[0],
        email=email,
        first_name=first_name,
        last_name=last_name,
        password=password,
    )


class RegistrationEdgeCaseTest(TestCase):
    def _post(self, email, first_name='Иван', last_name='Иванов'):
        return self.client.post(reverse('accounts:register'), {
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

    def test_username_generated_from_email(self):
        self._post('john@example.com')
        user = User.objects.get(email='john@example.com')
        self.assertEqual(user.username, 'john')

    def test_username_collision_gets_suffix(self):
        # Первый пользователь занимает username 'john'
        User.objects.create_user(username='john', email='john@other.com', password='x')
        self._post('john@example.com')
        user = User.objects.get(email='john@example.com')
        self.assertEqual(user.username, 'john1')

    def test_duplicate_email_does_not_create_user(self):
        self._post('dup@example.com')
        self._post('dup@example.com')
        self.assertEqual(User.objects.filter(email='dup@example.com').count(), 1)

    def test_register_logs_in_user(self):
        response = self.client.post(reverse('accounts:register'), {
            'first_name': 'Авто', 'last_name': 'Логин',
            'email': 'auto@example.com',
            'password1': 'StrongPass123!', 'password2': 'StrongPass123!',
        }, follow=True)
        self.assertTrue(response.wsgi_request.user.is_authenticated)


class ProfileViewTest(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_profile_get_returns_200(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)

    def test_profile_shows_only_own_orders(self):
        other_user = make_user(email='other@example.com')
        own_order = Order.objects.create(
            user=self.user,
            first_name='Анна', last_name='Смирнова',
            email='user@example.com', phone='+79001234567',
            delivery_method='pickup', payment_method='cash',
            total_price='500.00',
        )
        Order.objects.create(
            user=other_user,
            first_name='Другой', last_name='Пользователь',
            email='other@example.com', phone='+79001234568',
            delivery_method='delivery', payment_method='card',
            total_price='1000.00',
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse('accounts:profile'))
        orders = list(response.context['orders'])
        self.assertEqual(orders, [own_order])

    def test_profile_update_saves_data(self):
        self.client.force_login(self.user)
        self.client.post(reverse('accounts:profile'), {
            'first_name': 'Мария',
            'last_name': 'Смирнова',
            'email': 'user@example.com',
        })
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Мария')

    def test_profile_update_shows_success_message(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:profile'), {
            'first_name': 'Мария',
            'last_name': 'Смирнова',
            'email': 'user@example.com',
        }, follow=True)
        messages = list(response.context['messages'])
        self.assertTrue(any('успешно' in str(m) for m in messages))

    def test_profile_invalid_form_shows_error_message(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:profile'), {
            'first_name': 'Мария',
            'last_name': 'Смирнова',
            'email': 'не-email',
        }, follow=True)
        messages = list(response.context['messages'])
        self.assertTrue(any('ошибка' in str(m).lower() for m in messages))
