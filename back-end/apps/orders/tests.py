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

    def test_checkout_receipt_and_idor_protection(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        other_user = User.objects.create_user(username='other_user', password='password123')
        self.client.force_login(self.user)

        # Add item and checkout
        self.client.post(reverse('orders:add_product_to_cart'), {
            'product_id': self.product.id,
            'quantity': 1,
            'size': 'M',
        })
        checkout_resp = self.client.post(reverse('orders:checkout'), {
            'full_name': 'سارة العتيبي',
            'phone': '0512345678',
            'city': 'الرياض',
            'district': 'الملقا',
            'street': 'شارع أنس',
            'national_address': 'RRRD1234',
            'details': 'شقة 4',
        })
        self.assertEqual(checkout_resp.status_code, 302)
        order = Order.objects.first()
        self.assertIsNotNone(order)
        self.assertEqual(order.shipping_address['full_name'], 'سارة العتيبي')

        # Upload invalid extension rejected
        bad_file = SimpleUploadedFile('malware.exe', b'MZ', content_type='application/octet-stream')
        self.client.post(reverse('orders:payment_receipt', kwargs={'order_number': order.order_number}), {
            'sender_name': 'سارة العتيبي',
            'receipt_file': bad_file,
        })
        order.refresh_from_db()
        self.assertEqual(order.status, 'awaiting_payment')

        # Upload valid receipt succeeds
        good_file = SimpleUploadedFile('receipt.png', b'\x89PNG\r\n\x1a\n', content_type='image/png')
        receipt_resp = self.client.post(reverse('orders:payment_receipt', kwargs={'order_number': order.order_number}), {
            'sender_name': 'سارة العتيبي',
            'receipt_file': good_file,
        })
        self.assertEqual(receipt_resp.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, 'payment_review')

        # Owner can access detail & protected receipt file
        self.assertEqual(self.client.get(reverse('orders:order_detail', kwargs={'order_number': order.order_number})).status_code, 200)
        self.assertEqual(self.client.get(reverse('orders:order_receipt_file', kwargs={'order_number': order.order_number})).status_code, 200)

        # Anonymous user is blocked (403)
        self.client.logout()
        self.assertEqual(self.client.get(reverse('orders:order_detail', kwargs={'order_number': order.order_number})).status_code, 403)
        self.assertEqual(self.client.get(reverse('orders:payment_receipt', kwargs={'order_number': order.order_number})).status_code, 403)
        self.assertEqual(self.client.get(reverse('orders:order_receipt_file', kwargs={'order_number': order.order_number})).status_code, 403)

        # Another authenticated user is blocked (403)
        self.client.force_login(other_user)
        self.assertEqual(self.client.get(reverse('orders:order_detail', kwargs={'order_number': order.order_number})).status_code, 403)
        self.assertEqual(self.client.get(reverse('orders:order_receipt_file', kwargs={'order_number': order.order_number})).status_code, 403)
