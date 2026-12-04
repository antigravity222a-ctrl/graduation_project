from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

from apps.group_orders.models import GroupOrder, GroupOrderSlot
from apps.group_orders.services import GroupOrderService
from apps.customizer.models import PricingConfig
from apps.orders.models import Cart

class GroupOrdersTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.leader = User.objects.create_user(username='leader', password='pass123456')
        self.client.force_login(self.leader)

        PricingConfig.objects.create(key='base_per_jacket', value=Decimal('190.00'), description='Base')
        PricingConfig.objects.create(key='tier_7_14', value=Decimal('180.00'), description='Tier 7-14')
        PricingConfig.objects.create(key='tier_15_29', value=Decimal('170.00'), description='Tier 15-29')
        PricingConfig.objects.create(key='tier_30_60', value=Decimal('165.00'), description='Tier 30+')

    def test_create_group_and_join_workflow(self):
        # 1. Create group
        group = GroupOrderService.create_group(
            leader=self.leader,
            title='خريجات 2026',
            planned_count=20,
            shared_config={'colors': {'body': '#5a1530'}}
        )
        self.assertIsNotNone(group.invite_code)
        self.assertTrue(group.invite_code.startswith('SEC26-'))

        # 2. Student joins group
        slot = GroupOrderService.join_group(
            invite_code=group.invite_code,
            student_name='ريم العتيبي',
            student_phone='0512345678'
        )
        self.assertEqual(slot.group, group)
        self.assertEqual(slot.student_name, 'ريم العتيبي')

        # 3. Student customizes slot
        slot_updated = GroupOrderService.update_slot(
            slot=slot,
            size='L',
            student_name='ريم العتيبي',
            student_name_on_back='REEM',
            notes='تطريز ذهبي'
        )
        self.assertTrue(slot_updated.is_customized)
        self.assertEqual(slot_updated.size, 'L')

        # 4. Lock group
        GroupOrderService.toggle_lock(group)
        self.assertTrue(group.is_locked)

        # 5. Convert to cart
        cart = Cart.objects.create()
        item = GroupOrderService.convert_to_cart(group=group, cart=cart)
        self.assertEqual(cart.total_count, 2)
        # Unit price for 2 pieces is 190.00
        self.assertEqual(item.unit_price, Decimal('190.00'))

    def test_slot_customize_idor_and_sizes(self):
        group = GroupOrderService.create_group(
            leader=self.leader,
            title='دفعة 2026',
            planned_count=10,
            shared_config={'colors': {'body': '#1a1a1a'}}
        )
        slot = GroupOrderService.join_group(
            invite_code=group.invite_code,
            student_name='نورة',
            student_phone='0555555555'
        )
        # Leader can access
        resp_leader = self.client.get(reverse('group_orders:slot_customize', kwargs={'slot_id': slot.id}))
        self.assertEqual(resp_leader.status_code, 200)
        self.assertIn('2XL', resp_leader.context['sizes'])

        # Unrelated user is blocked (403)
        outsider = User.objects.create_user(username='outsider', password='pass123456')
        self.client.force_login(outsider)
        resp_outsider = self.client.get(reverse('group_orders:slot_customize', kwargs={'slot_id': slot.id}))
        self.assertEqual(resp_outsider.status_code, 403)
