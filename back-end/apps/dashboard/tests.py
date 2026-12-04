from decimal import Decimal
from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone

from apps.accounts.models import StaffAccount
from apps.orders.models import Order
from apps.dashboard.models import AdminAuditLog
from apps.dashboard.permissions import (
    get_user_staff_role,
    has_capability,
    can_transition_order_status,
    record_admin_audit,
)


class DashboardPhaseBTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.customer = User.objects.create_user(username='customer1', password='pass123456')
        self.admin_user = User.objects.create_user(username='staff_admin', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)

        self.reviewer_user = User.objects.create_user(username='staff_reviewer', password='pass123456')
        StaffAccount.objects.create(user=self.reviewer_user, role='reviewer', active=True)

        self.designer_user = User.objects.create_user(username='staff_designer', password='pass123456')
        StaffAccount.objects.create(user=self.designer_user, role='designer', active=True)

        self.production_user = User.objects.create_user(username='staff_prod', password='pass123456')
        StaffAccount.objects.create(user=self.production_user, role='production', active=True)

        self.inactive_staff = User.objects.create_user(username='staff_inactive', password='pass123456')
        StaffAccount.objects.create(user=self.inactive_staff, role='reviewer', active=False, deleted_at=timezone.now())

        self.order = Order.objects.create(
            user=self.customer,
            order_number=778899,
            status='payment_review',
            total_price=Decimal('220.00'),
            bank_sender_name='سارة أحمد',
        )

    def test_anonymous_and_customer_blocked(self):
        # Anonymous -> redirect to login for HTML, 401 for API
        self.assertEqual(self.client.get(reverse('dashboard:overview')).status_code, 302)
        self.assertEqual(
            self.client.get(reverse('dashboard:api_search'), {'q': '778899'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest').status_code,
            401
        )

        # Customer -> 403
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse('dashboard:overview')).status_code, 403)
        self.assertEqual(
            self.client.get(reverse('dashboard:api_notifications'), HTTP_X_REQUESTED_WITH='XMLHttpRequest').status_code,
            403
        )

        # Inactive staff -> 403
        self.client.force_login(self.inactive_staff)
        self.assertEqual(self.client.get(reverse('dashboard:overview')).status_code, 403)

    def test_all_active_staff_roles_can_access_overview(self):
        for staff_user in [self.admin_user, self.reviewer_user, self.designer_user, self.production_user]:
            self.client.force_login(staff_user)
            resp = self.client.get(reverse('dashboard:overview'))
            self.assertEqual(resp.status_code, 200)
            self.assertContains(resp, 'YARA')

    def test_rbac_capability_and_order_transition_matrix(self):
        self.assertEqual(get_user_staff_role(self.customer), None)
        self.assertTrue(has_capability(self.admin_user, 'staff.manage'))
        self.assertFalse(has_capability(self.reviewer_user, 'staff.manage'))
        self.assertTrue(has_capability(self.reviewer_user, 'orders.verify_payment'))
        self.assertFalse(has_capability(self.designer_user, 'orders.verify_payment'))
        self.assertTrue(has_capability(self.designer_user, 'customizer.assets'))
        self.assertFalse(has_capability(self.production_user, 'customizer.assets'))

        self.assertTrue(can_transition_order_status(self.reviewer_user, 'reviewing'))
        self.assertFalse(can_transition_order_status(self.reviewer_user, 'producing'))
        self.assertTrue(can_transition_order_status(self.designer_user, 'designing'))
        self.assertFalse(can_transition_order_status(self.designer_user, 'shipped'))
        self.assertTrue(can_transition_order_status(self.production_user, 'shipped'))
        self.assertFalse(can_transition_order_status(self.production_user, 'reviewing'))

    def test_global_search_and_notifications_scoping(self):
        self.client.force_login(self.reviewer_user)
        search_resp = self.client.get(reverse('dashboard:api_search'), {'q': '778899'})
        self.assertEqual(search_resp.status_code, 200)
        results = search_resp.json()['results']
        self.assertTrue(any(r['type'] == 'order' and '778899' in r['title'] for r in results))

        # Reviewer cannot search users
        user_search = self.client.get(reverse('dashboard:api_search'), {'q': 'customer1'}).json()['results']
        self.assertFalse(any(r['type'] == 'user' for r in user_search))

        # Admin can search users
        self.client.force_login(self.admin_user)
        admin_user_search = self.client.get(reverse('dashboard:api_search'), {'q': 'customer1'}).json()['results']
        self.assertTrue(any(r['type'] == 'user' for r in admin_user_search))

        # Notifications show pending payment review
        notif_resp = self.client.get(reverse('dashboard:api_notifications'))
        self.assertEqual(notif_resp.status_code, 200)
        self.assertEqual(notif_resp.json()['count'], 1)

    def test_admin_audit_log_recording(self):
        req = self.factory.post('/dashboard/')
        req.user = self.admin_user
        record_admin_audit(req, action='staff.role_update', target_model='StaffAccount', target_id='1', summary='Updated role')
        self.assertEqual(AdminAuditLog.objects.count(), 1)
        log = AdminAuditLog.objects.first()
        self.assertEqual(log.actor, self.admin_user)
        self.assertEqual(log.action, 'staff.role_update')


class DashboardPhaseCTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.customer = User.objects.create_user(username='cust_c', password='pass123456')
        self.admin_user = User.objects.create_user(username='admin_c', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)

        self.reviewer_user = User.objects.create_user(username='rev_c', password='pass123456')
        StaffAccount.objects.create(user=self.reviewer_user, role='reviewer', active=True)

        self.designer_user = User.objects.create_user(username='des_c', password='pass123456')
        StaffAccount.objects.create(user=self.designer_user, role='designer', active=True)

        self.production_user = User.objects.create_user(username='prod_c', password='pass123456')
        StaffAccount.objects.create(user=self.production_user, role='production', active=True)

        self.order = Order.objects.create(
            user=self.customer,
            order_number=990011,
            status='payment_review',
            subtotal=Decimal('190.00'),
            shipping_cost=Decimal('30.00'),
            total_price=Decimal('220.00'),
            bank_sender_name='نورة محمد',
        )

    def test_overview_kpis_and_range_filter(self):
        self.client.force_login(self.admin_user)
        resp = self.client.get(reverse('dashboard:overview'), {'range': '30d'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['stats']['total_revenue'], Decimal('220.00'))
        self.assertEqual(resp.context['stats']['pending_payment_review'], 1)

    def test_orders_list_filter_and_csv_export_rbac(self):
        self.client.force_login(self.reviewer_user)
        resp = self.client.get(reverse('dashboard:orders_list'), {'q': '990011', 'status': 'payment_review'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '990011')

        # Reviewer cannot export CSV
        csv_forbidden = self.client.get(reverse('dashboard:orders_list'), {'export': 'csv'})
        self.assertEqual(csv_forbidden.status_code, 403)

        # Admin can export CSV
        self.client.force_login(self.admin_user)
        csv_ok = self.client.get(reverse('dashboard:orders_list'), {'export': 'csv'})
        self.assertEqual(csv_ok.status_code, 200)
        self.assertIn('990011', csv_ok.content.decode('utf-8-sig'))

    def test_payment_verification_and_role_transitions(self):
        url = reverse('dashboard:order_detail', kwargs={'order_number': 990011})

        # Designer cannot verify payment
        self.client.force_login(self.designer_user)
        self.assertEqual(
            self.client.post(url, {'action': 'verify_payment', 'decision': 'approve'}).status_code,
            403
        )

        # Reviewer approves payment -> moves to reviewing & logs audit
        self.client.force_login(self.reviewer_user)
        resp = self.client.post(url, {'action': 'verify_payment', 'decision': 'approve', 'notes': 'تم التحقق'})
        self.assertEqual(resp.status_code, 302)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'reviewing')
        self.assertTrue(AdminAuditLog.objects.filter(action='order.payment_approved', target_id='990011').exists())

        # Designer moves to designing, blocked from shipped
        self.client.force_login(self.designer_user)
        self.assertEqual(
            self.client.post(url, {'action': 'transition_status', 'new_status': 'shipped'}).status_code,
            403
        )
        self.client.post(url, {'action': 'transition_status', 'new_status': 'designing'})
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'designing')

        # Production updates tracking & moves to shipped
        self.client.force_login(self.production_user)
        self.client.post(url, {'action': 'update_tracking', 'tracking_number': 'SMSA-123456'})
        self.client.post(url, {'action': 'transition_status', 'new_status': 'shipped'})
        self.order.refresh_from_db()
        self.assertEqual(self.order.tracking_number, 'SMSA-123456')
        self.assertEqual(self.order.status, 'shipped')
