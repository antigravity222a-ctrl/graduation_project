from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
import json

from apps.customizer.models import PricingConfig
from apps.customizer.services import PricingEngine

class PricingEngineTest(TestCase):
    def setUp(self):
        # Setup pricing matrix
        PricingConfig.objects.create(key='base_per_jacket', value=Decimal('190.00'), description='Base')
        PricingConfig.objects.create(key='tier_7_14', value=Decimal('180.00'), description='Tier 7-14')
        PricingConfig.objects.create(key='tier_15_29', value=Decimal('170.00'), description='Tier 15-29')
        PricingConfig.objects.create(key='tier_30_60', value=Decimal('165.00'), description='Tier 30+')
        PricingConfig.objects.create(key='leather_body', value=Decimal('30.00'), description='Leather')
        PricingConfig.objects.create(key='inner_print', value=Decimal('30.00'), description='Inner')
        PricingConfig.objects.create(key='glitter_extra', value=Decimal('30.00'), description='Glitter')
        PricingConfig.objects.create(key='library_free_count', value=Decimal('3'), description='Free')
        PricingConfig.objects.create(key='library_patch_price', value=Decimal('10.00'), description='Extra Patch')

    def test_single_jacket_base_price(self):
        config = {
            'materials': {'body': 'cotton', 'sleeves': 'cotton'},
            'back': {'glitter': False},
            'finishing': {'innerPrintEnabled': False},
            'front': {},
            'sleeves': {}
        }
        res = PricingEngine.calculate_single_jacket(config, quantity=1)
        self.assertEqual(res['base_unit_price'], Decimal('190.00'))
        self.assertEqual(res['addons_total'], Decimal('0.00'))
        self.assertEqual(res['final_single_price'], Decimal('190.00'))

    def test_volume_discount_tiers(self):
        config = {'materials': {'body': 'cotton'}, 'back': {}, 'finishing': {}}
        
        # 1-6 pieces: 190 SAR
        res1 = PricingEngine.calculate_single_jacket(config, quantity=5)
        self.assertEqual(res1['base_unit_price'], Decimal('190.00'))
        
        # 7-14 pieces: 180 SAR
        res2 = PricingEngine.calculate_single_jacket(config, quantity=10)
        self.assertEqual(res2['base_unit_price'], Decimal('180.00'))

        # 15-29 pieces: 170 SAR
        res3 = PricingEngine.calculate_single_jacket(config, quantity=20)
        self.assertEqual(res3['base_unit_price'], Decimal('170.00'))

        # 30+ pieces: 165 SAR
        res4 = PricingEngine.calculate_single_jacket(config, quantity=50)
        self.assertEqual(res4['base_unit_price'], Decimal('165.00'))

    def test_addons_calculation(self):
        config = {
            'materials': {'body': 'leather', 'sleeves': 'leather'},  # +30 leather body
            'back': {'glitter': True},                               # +30 glitter
            'finishing': {'innerPrintEnabled': True},                 # +30 inner print
            'front': {'leftChest': {'url': 'patch.png'}, 'rightChest': {'url': 'patch.png'}},
            'sleeves': {
                'right': {'top': {'url': 'p1.png'}, 'middle': {'url': 'p2.png'}},  # total 4 patches -> 1 extra (+10)
            }
        }
        res = PricingEngine.calculate_single_jacket(config, quantity=1)
        # Addons: 30 + 30 + 30 + 10 = 100
        self.assertEqual(res['addons_total'], Decimal('100.00'))
        self.assertEqual(res['final_single_price'], Decimal('290.00'))


class CustomizerViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_customizer_page_renders(self):
        response = self.client.get(reverse('customizer:jacket_customizer'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'مصمم جاكيت التخرج')

    def test_api_calculate_price_endpoint(self):
        payload = {
            'config': {
                'materials': {'body': 'cotton'},
                'back': {'glitter': False},
                'finishing': {'innerPrintEnabled': False}
            },
            'quantity': 1
        }
        response = self.client.post(
            reverse('customizer:api_calculate_price'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['base_unit_price'], 190.0)

    def test_api_drafts_requires_auth_json_401(self):
        response = self.client.get(reverse('customizer:api_drafts'))
        self.assertEqual(response.status_code, 401)

    def test_api_upload_rejects_disallowed_extension(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        bad_file = SimpleUploadedFile('script.exe', b'MZ', content_type='application/octet-stream')
        response = self.client.post(reverse('customizer:api_upload'), {'file': bad_file})
        self.assertEqual(response.status_code, 400)
