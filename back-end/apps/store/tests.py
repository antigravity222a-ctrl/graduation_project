from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from apps.store.models import Category, Product

class StoreViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='طقم التخرج', slug='graduation-set', is_active=True)
        self.product = Product.objects.create(
            name='طقم تخرج ملكي',
            slug='royal-set',
            category=self.category,
            base_price=Decimal('320.00'),
            is_published=True,
            is_featured=True
        )

    def test_index_page(self):
        response = self.client.get(reverse('store:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'طقم التخرج')

    def test_shop_page(self):
        response = self.client.get(reverse('store:shop'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'طقم تخرج ملكي')

    def test_product_detail_page(self):
        response = self.client.get(reverse('store:product_detail', kwargs={'slug': 'royal-set'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '320')

    def test_gallery_and_policies(self):
        self.assertEqual(self.client.get(reverse('store:gallery')).status_code, 200)
        self.assertEqual(self.client.get(reverse('store:policies')).status_code, 200)

    def test_shop_search_query_filters_products(self):
        Product.objects.create(
            name='بروش تخرج مذهب',
            slug='gold-brooch',
            category=self.category,
            base_price=Decimal('45.00'),
            is_published=True
        )
        resp = self.client.get(reverse('store:shop'), {'q': 'بروش'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'بروش تخرج مذهب')
        self.assertNotContains(resp, 'طقم تخرج ملكي')
