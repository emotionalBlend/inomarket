from django.test import TestCase, Client
from django.urls import reverse
from .models import User, Product, Category, CarBrand, CarModel


REGISTER_DATA = {
    'first_name': 'Иван',
    'last_name': 'Иванов',
    'email': 'test@example.com',
    'password1': 'StrongPass123!',
    'password2': 'StrongPass123!',
}


class RegistrationTest(TestCase):
    def test_register_creates_user(self):
        self.client.post(reverse('accounts:register'), REGISTER_DATA)
        self.assertEqual(User.objects.filter(email='test@example.com').count(), 1)

    def test_register_redirects_after_success(self):
        response = self.client.post(reverse('accounts:register'), REGISTER_DATA)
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


class ProductFilterTest(TestCase):
    def setUp(self):
        self.cat_engine = Category.objects.create(category_name='Двигатель')
        self.cat_brakes = Category.objects.create(category_name='Тормоза')
        self.brand = CarBrand.objects.create(brand_name='Toyota')
        self.car_model = CarModel.objects.create(model_name='Camry', brand=self.brand)
        self.p_cheap = Product.objects.create(
            product_name='Фильтр масляный',
            price='300.00',
            stock_quantity=10,
            category=self.cat_engine,
        )
        self.p_expensive = Product.objects.create(
            product_name='Тормозной диск',
            price='2500.00',
            stock_quantity=3,
            category=self.cat_brakes,
        )
        self.p_compatible = Product.objects.create(
            product_name='Свеча зажигания',
            price='150.00',
            stock_quantity=20,
            category=self.cat_engine,
        )
        self.p_compatible.compatible_cars.add(self.car_model)

    def test_filter_by_category(self):
        response = self.client.get(
            reverse('main:index'), {'category': self.cat_engine.category_id}
        )
        self.assertContains(response, 'Фильтр масляный')
        self.assertNotContains(response, 'Тормозной диск')

    def test_filter_by_price_range(self):
        response = self.client.get(
            reverse('main:index'), {'price_min': '200', 'price_max': '1000'}
        )
        self.assertContains(response, 'Фильтр масляный')
        self.assertNotContains(response, 'Тормозной диск')

    def test_sort_by_price_asc(self):
        response = self.client.get(reverse('main:index'), {'sort': 'price_asc'})
        products = list(response.context['products'])
        prices = [p.price for p in products]
        self.assertEqual(prices, sorted(prices))

    def test_filter_by_car_model(self):
        response = self.client.get(
            reverse('main:index'), {'car_model': self.car_model.model_id}
        )
        self.assertContains(response, 'Свеча зажигания')
        self.assertNotContains(response, 'Фильтр масляный')

    def test_static_pages_return_200(self):
        for url_name in ('main:about', 'main:contact', 'main:payment'):
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)
