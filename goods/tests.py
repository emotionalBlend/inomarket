from django.test import TestCase
from django.urls import reverse
from main.models import Product, Category, Backorder


class ProductDetailTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(category_name='Двигатель')
        self.product = Product.objects.create(
            product_name='Поршень',
            price='1500.00',
            stock_quantity=5,
            category=self.category,
        )
        self.out_of_stock = Product.objects.create(
            product_name='Клапан редкий',
            price='800.00',
            stock_quantity=0,
            category=self.category,
        )

    def test_product_detail_returns_200(self):
        response = self.client.get(
            reverse('catalog:product_detail', args=[self.product.product_id])
        )
        self.assertEqual(response.status_code, 200)

    def test_product_detail_shows_name(self):
        response = self.client.get(
            reverse('catalog:product_detail', args=[self.product.product_id])
        )
        self.assertContains(response, 'Поршень')

    def test_similar_products_shown(self):
        Product.objects.create(
            product_name='Кольцо поршневое',
            price='300.00',
            stock_quantity=8,
            category=self.category,
        )
        response = self.client.get(
            reverse('catalog:product_detail', args=[self.product.product_id])
        )
        self.assertContains(response, 'Кольцо поршневое')

    def test_current_product_not_in_similar(self):
        response = self.client.get(
            reverse('catalog:product_detail', args=[self.product.product_id])
        )
        similar = response.context['similar_products']
        self.assertNotIn(self.product, similar)

    def test_nonexistent_product_returns_404(self):
        response = self.client.get(
            reverse('catalog:product_detail', args=[99999])
        )
        self.assertEqual(response.status_code, 404)

    def test_backorder_form_in_context(self):
        response = self.client.get(
            reverse('catalog:product_detail', args=[self.out_of_stock.product_id])
        )
        self.assertIn('backorder_form', response.context)

    def test_backorder_post_creates_record(self):
        self.client.post(
            reverse('catalog:product_detail', args=[self.out_of_stock.product_id]),
            {
                'quantity': 2,
                'first_name': 'Иван',
                'last_name': 'Иванов',
                'email': 'ivan@example.com',
                'phone': '+79991234567',
            },
        )
        self.assertEqual(
            Backorder.objects.filter(product=self.out_of_stock).count(), 1
        )

    def test_backorder_post_redirects(self):
        response = self.client.post(
            reverse('catalog:product_detail', args=[self.out_of_stock.product_id]),
            {
                'quantity': 2,
                'first_name': 'Иван',
                'last_name': 'Иванов',
                'email': 'ivan@example.com',
                'phone': '+79991234567',
            },
        )
        self.assertRedirects(
            response,
            reverse('catalog:product_detail', args=[self.out_of_stock.product_id])
        )


class CategoryDetailTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(category_name='Тормоза')
        self.other_category = Category.objects.create(category_name='Двигатель')
        self.product = Product.objects.create(
            product_name='Тормозной диск',
            price='2000.00',
            stock_quantity=3,
            category=self.category,
        )
        Product.objects.create(
            product_name='Поршень',
            price='1500.00',
            stock_quantity=5,
            category=self.other_category,
        )

    def test_category_detail_returns_200(self):
        response = self.client.get(
            reverse('catalog:category_detail', args=[self.category.category_id])
        )
        self.assertEqual(response.status_code, 200)

    def test_category_detail_shows_products(self):
        response = self.client.get(
            reverse('catalog:category_detail', args=[self.category.category_id])
        )
        self.assertContains(response, 'Тормозной диск')

    def test_other_category_products_not_shown(self):
        response = self.client.get(
            reverse('catalog:category_detail', args=[self.category.category_id])
        )
        self.assertNotContains(response, 'Поршень')

    def test_nonexistent_category_returns_404(self):
        response = self.client.get(
            reverse('catalog:category_detail', args=[99999])
        )
        self.assertEqual(response.status_code, 404)
