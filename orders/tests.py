from django.test import TestCase
from django.urls import reverse
from main.models import User, Product, Category, Order

ORDER_DATA = {
    'first_name': 'Иван',
    'last_name': 'Иванов',
    'email': 'ivan@test.com',
    'phone': '+79001234567',
    'address': 'г. Москва, ул. Тестовая, 1',
    'delivery_method': 'delivery',
    'payment_method': 'card',
    'comment': '',
}


class OrderCreateTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(category_name='Фильтры')
        self.product = Product.objects.create(
            product_name='Масляный фильтр',
            price='350.00',
            stock_quantity=10,
            category=self.category,
        )

    def _add_to_cart(self, quantity=1):
        self.client.post(
            reverse('cart:cart_add', args=[self.product.product_id]),
            {'quantity': quantity, 'update': False},
        )

    def test_empty_cart_redirects_to_cart(self):
        response = self.client.get(reverse('orders:order_create'))
        self.assertRedirects(response, reverse('cart:cart_detail'))

    def test_order_create_get_returns_200(self):
        self._add_to_cart()
        response = self.client.get(reverse('orders:order_create'))
        self.assertEqual(response.status_code, 200)

    def test_order_create_post_creates_order(self):
        self._add_to_cart()
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        self.assertEqual(Order.objects.count(), 1)

    def test_order_create_reduces_stock(self):
        self._add_to_cart(quantity=3)
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 7)

    def test_order_create_clears_cart(self):
        self._add_to_cart()
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        cart = self.client.session.get('cart', {})
        self.assertEqual(cart, {})

    def test_insufficient_stock_shows_error(self):
        self._add_to_cart(quantity=9)
        self.product.stock_quantity = 2
        self.product.save()
        response = self.client.post(reverse('orders:order_create'), ORDER_DATA)
        messages = list(response.context['messages'])
        self.assertTrue(any('недостаточно' in str(m) for m in messages))

    def test_insufficient_stock_does_not_create_order(self):
        self._add_to_cart(quantity=9)
        self.product.stock_quantity = 2
        self.product.save()
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        self.assertEqual(Order.objects.count(), 0)

    def test_order_linked_to_authenticated_user(self):
        user = User.objects.create_user(
            username='buyer',
            email='buyer@test.com',
            password='TestPass123!',
        )
        self.client.login(username='buyer@test.com', password='TestPass123!')
        self._add_to_cart()
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        order = Order.objects.first()
        self.assertEqual(order.user, user)

    def test_anonymous_order_has_no_user(self):
        self._add_to_cart()
        self.client.post(reverse('orders:order_create'), ORDER_DATA)
        order = Order.objects.first()
        self.assertIsNone(order.user)
