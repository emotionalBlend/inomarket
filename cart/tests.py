from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from main.models import Product, Category


def make_product(name='Фильтр', price='500.00', stock=10, category=None):
    if category is None:
        category, _ = Category.objects.get_or_create(category_name='Тест')
    return Product.objects.create(
        product_name=name, price=price, stock_quantity=stock, category=category
    )


class CartViewTest(TestCase):
    def setUp(self):
        self.product = make_product()

    def _add(self, product=None, quantity=1, update=False):
        p = product or self.product
        return self.client.post(
            reverse('cart:cart_add', args=[p.product_id]),
            {'quantity': quantity, 'update': update},
        )

    def test_add_twice_increments_quantity(self):
        self._add(quantity=1)
        self._add(quantity=2)
        cart = self.client.session['cart']
        self.assertEqual(cart[str(self.product.product_id)]['quantity'], 3)

    def test_add_with_update_replaces_quantity(self):
        self._add(quantity=5)
        self._add(quantity=2, update=True)
        cart = self.client.session['cart']
        self.assertEqual(cart[str(self.product.product_id)]['quantity'], 2)

    def test_remove_view_deletes_item(self):
        self._add()
        response = self.client.get(
            reverse('cart:cart_remove', args=[self.product.product_id])
        )
        self.assertEqual(response.status_code, 302)
        cart = self.client.session.get('cart', {})
        self.assertNotIn(str(self.product.product_id), cart)

    def test_cart_detail_shows_added_product(self):
        self._add()
        response = self.client.get(reverse('cart:cart_detail'))
        self.assertContains(response, 'Фильтр')

    def test_invalid_quantity_not_added(self):
        # quantity=10 выходит за пределы допустимых значений (1–9)
        self._add(quantity=10)
        cart = self.client.session.get('cart', {})
        self.assertNotIn(str(self.product.product_id), cart)


class CartCalculationTest(TestCase):
    def setUp(self):
        category = Category.objects.create(category_name='Расчёты')
        self.p1 = make_product('Деталь А', price='500.00', stock=10, category=category)
        self.p2 = make_product('Деталь Б', price='200.00', stock=10, category=category)

    def _add(self, product, quantity):
        self.client.post(
            reverse('cart:cart_add', args=[product.product_id]),
            {'quantity': quantity, 'update': False},
        )

    def test_len_sums_all_quantities(self):
        self._add(self.p1, 3)
        self._add(self.p2, 2)
        response = self.client.get(reverse('cart:cart_detail'))
        self.assertEqual(len(response.context['cart']), 5)

    def test_total_price_is_correct(self):
        self._add(self.p1, 2)   # 500 * 2 = 1000
        self._add(self.p2, 3)   # 200 * 3 = 600
        response = self.client.get(reverse('cart:cart_detail'))
        self.assertEqual(response.context['cart'].get_total_price(), Decimal('1600.00'))
