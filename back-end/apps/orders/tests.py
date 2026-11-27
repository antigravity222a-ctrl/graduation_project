from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
import json

from apps.store.models import Category, Product
from apps.orders.models import Cart, CartItem, Order, OrderItem
from apps.orders.services import OrderService
from apps.customizer.models import PricingConfig

class OrdersTest(TestCase):
    def setUp(self):
        self.client = Client()
        # Seed pricing config
        PricingConfig.objects.create(key='base_per_jacket', value=Decimal('190.00'), description='Base')
        PricingConfig.objects.create(key='tier_7_14', value=Decimal('180.00'), description='Tier 7-14')
        PricingConfig.objects.create(key='tier_15_29', value=Decimal('170.00'), description='Tier 15-29')
        PricingConfig.objects.create(key='tier_30_60', value=Decimal('165.00'), description='Tier 30+')

        self.user = User.objects.create_user(username='grad2026', password='password123', first_name='أسيل')
        self.category = Category.objects.create(name='أطقم التخرج', slug='grad-sets')
        self.product = Product.objects.create(
            name='طقم تخرج ملكي',
            slug='royal-set',
            category=self.category,
            base_price=Decimal('320.00'),
            is_published=True
        )

    def test_cart_page_renders_empty(self):
        response = self.client.get(reverse('orders:cart'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'سلة المشتريات فارغة')

    def test_add_ready_made_product_to_cart(self):
        response = self.client.post(reverse('orders:add_product_to_cart'), {
            'product_id': self.product.id,
            'quantity': 2,
            'size': 'L',
            'embroidery_name': 'أسيل الشمري',
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        cart = Cart.objects.first()
        self.assertIsNotNone(cart)
        self.assertEqual(cart.total_count, 2)
        self.assertEqual(cart.subtotal, Decimal('640.00'))

    def test_add_custom_jacket_to_cart_ajax(self):
        payload = {
            'config': {
                'materials': {'body': 'cotton', 'sleeves': 'cotton'},
                'colors': {'body': '#1a1a1a', 'sleeves': '#f5f5f5'},
                'back': {'glitter': False},
                'finishing': {'size': 'M', 'innerPrintEnabled': False}
            },
            'size': 'M',
            'quantity': 1
        }
        response = self.client.post(
            reverse('orders:add_custom_jacket_to_cart'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        cart = Cart.objects.first()
        self.assertEqual(cart.total_count, 1)
        self.assertEqual(cart.subtotal, Decimal('190.00'))
