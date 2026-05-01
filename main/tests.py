from django.test import TestCase, Client
from django.urls import reverse
from .models import User, Product, Category


class RegistrationTest(TestCase):
    def test_register_creates_user(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'testuser',
            'email': 'test@example.com',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(User.objects.filter(username='testuser').count(), 1)

    def test_register_redirects_after_success(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'testuser2',
            'email': 'test2@example.com',
            'first_name': 'Пётр',
            'last_name': 'Петров',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)


class ProductListTest(TestCase):
    def setUp(self):
        category = Category.objects.create(category_name='Тест категория')
        Product.objects.create(
            product_name='Тестовая деталь',
            price='500.00',
            stock_quantity=10,
            category=category,
        )

    def test_index_returns_200(self):
        response = self.client.get(reverse('main:index'))
        self.assertEqual(response.status_code, 200)

    def test_index_shows_product(self):
        response = self.client.get(reverse('main:index'))
        self.assertContains(response, 'Тестовая деталь')

    def test_search_filters_products(self):
        response = self.client.get(reverse('main:index'), {'query': 'Тестовая'})
        self.assertContains(response, 'Тестовая деталь')

    def test_search_no_results(self):
        response = self.client.get(reverse('main:index'), {'query': 'несуществующий_товар_xyz'})
        self.assertContains(response, 'Нет найденных товаров')


class CartTest(TestCase):
    def setUp(self):
        category = Category.objects.create(category_name='Тест')
        self.product = Product.objects.create(
            product_name='Запчасть',
            price='1000.00',
            stock_quantity=5,
            category=category,
        )

    def test_add_to_cart(self):
        response = self.client.post(
            reverse('cart:cart_add', args=[self.product.product_id]),
            {'quantity': 1, 'update': False},
        )
        self.assertEqual(response.status_code, 302)
        cart = self.client.session.get('cart', {})
        self.assertIn(str(self.product.product_id), cart)

    def test_cart_detail_returns_200(self):
        response = self.client.get(reverse('cart:cart_detail'))
        self.assertEqual(response.status_code, 200)
