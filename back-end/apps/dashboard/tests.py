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


class DashboardPhaseDTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(username='admin_d', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)

        self.reviewer_user = User.objects.create_user(username='rev_d', password='pass123456')
        StaffAccount.objects.create(user=self.reviewer_user, role='reviewer', active=True)

        self.designer_user = User.objects.create_user(username='des_d', password='pass123456')
        StaffAccount.objects.create(user=self.designer_user, role='designer', active=True)

    def test_group_orders_dashboard_and_lock_rbac(self):
        from apps.group_orders.services import GroupOrderService
        group = GroupOrderService.create_group(
            leader=self.admin_user, title='دفعة طب', planned_count=20, shared_config={}
        )
        # Reviewer can view, cannot toggle lock (403)
        self.client.force_login(self.reviewer_user)
        self.assertEqual(self.client.get(reverse('dashboard:group_orders_list')).status_code, 200)
        self.assertEqual(
            self.client.post(reverse('dashboard:group_order_detail', kwargs={'group_id': group.id}), {'action': 'toggle_lock'}).status_code,
            403
        )
        # Admin can toggle lock
        self.client.force_login(self.admin_user)
        self.client.post(reverse('dashboard:group_order_detail', kwargs={'group_id': group.id}), {'action': 'toggle_lock'})
        group.refresh_from_db()
        self.assertEqual(group.status, 'locked')

    def test_catalog_crud_and_review_moderation(self):
        from apps.store.models import Category, Product, ProductReview
        cat = Category.objects.create(name='أطقم', slug='sets-d')
        prod = Product.objects.create(name='طقم 1', slug='set-1-d', category=cat, base_price=Decimal('300.00'))
        rev = ProductReview.objects.create(product=prod, author_name='مها', rating=4, comment='ممتاز', is_approved=False)

        # Reviewer can moderate review, cannot create product (403)
        self.client.force_login(self.reviewer_user)
        self.assertEqual(self.client.post(reverse('dashboard:catalog'), {'action': 'create_product', 'name': 'X', 'category_id': cat.id}).status_code, 403)
        self.client.post(reverse('dashboard:catalog'), {'action': 'moderate_review', 'review_id': rev.id, 'decision': 'approve'})
        rev.refresh_from_db()
        self.assertTrue(rev.is_approved)

        # Product detail computes real reviews_avg
        detail_resp = self.client.get(reverse('store:product_detail', kwargs={'slug': 'set-1-d'}))
        self.assertEqual(detail_resp.context['reviews_avg'], '4.0')

        # Admin can create product
        self.client.force_login(self.admin_user)
        self.client.post(reverse('dashboard:catalog'), {
            'action': 'create_product', 'name': 'بروش جديد', 'slug': 'new-brooch-d', 'category_id': cat.id, 'base_price': '50'
        })
        self.assertTrue(Product.objects.filter(slug='new-brooch-d').exists())

    def test_customizer_pricing_assets_and_draft_loading(self):
        from apps.customizer.models import PricingConfig, JacketColor, JacketDraft

        # Designer can add color, cannot update pricing (403)
        self.client.force_login(self.designer_user)
        self.assertEqual(self.client.post(reverse('dashboard:customizer_manage'), {'action': 'update_pricing', 'price_base_per_jacket': '200'}).status_code, 403)
        self.client.post(reverse('dashboard:customizer_manage'), {'action': 'create_color', 'name': 'ليلكي', 'hex': '#BE95C3', 'material': 'cotton'})
        self.assertTrue(JacketColor.objects.filter(name='ليلكي').exists())

        # Admin updates pricing
        self.client.force_login(self.admin_user)
        self.client.post(reverse('dashboard:customizer_manage'), {'action': 'update_pricing', 'price_base_per_jacket': '210'})
        self.assertEqual(PricingConfig.objects.get(key='base_per_jacket').value, Decimal('210.00'))

        # Draft loading in customizer_page_view
        draft = JacketDraft.objects.create(user=self.admin_user, name='مسودة 1', config={'quantity': 2})
        resp = self.client.get(reverse('customizer:jacket_customizer'), {'draft_id': draft.id})
        self.assertEqual(resp.status_code, 200)
        self.assertIn('مسودة 1', resp.context['initial_draft_json'])


class DashboardPhaseETest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(username='admin_e', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)

        self.reviewer_user = User.objects.create_user(username='rev_e', password='pass123456')
        StaffAccount.objects.create(user=self.reviewer_user, role='reviewer', active=True)

        self.customer = User.objects.create_user(username='cust_e', password='pass123456')

    def test_activity_log_and_export_rbac(self):
        AdminAuditLog.objects.create(actor=self.admin_user, action='test.act', summary='Test entry')

        # Reviewer can view activity, cannot export CSV (403)
        self.client.force_login(self.reviewer_user)
        self.assertEqual(self.client.get(reverse('dashboard:activity')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dashboard:activity'), {'export': 'csv'}).status_code, 403)

        # Admin can export CSV
        self.client.force_login(self.admin_user)
        csv_resp = self.client.get(reverse('dashboard:activity'), {'export': 'csv'})
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn('test.act', csv_resp.content.decode('utf-8-sig'))

    def test_users_and_staff_role_management(self):
        # Reviewer blocked from /dashboard/users/ (403)
        self.client.force_login(self.reviewer_user)
        self.assertEqual(self.client.get(reverse('dashboard:users_list')).status_code, 403)

        # Admin assigns designer role to customer and toggles active
        self.client.force_login(self.admin_user)
        self.client.post(reverse('dashboard:users_list'), {
            'action': 'set_staff_role',
            'user_id': self.customer.id,
            'role': 'designer',
            'staff_active': 'on',
        })
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.staff_account.role, 'designer')
        self.assertTrue(self.customer.staff_account.active)

        # Cannot deactivate self
        self.client.post(reverse('dashboard:users_list'), {'action': 'toggle_active', 'user_id': self.admin_user.id})
        self.admin_user.refresh_from_db()
        self.assertTrue(self.admin_user.is_active)

    def test_dynamic_site_settings_and_customer_suggestions(self):
        import json
        from apps.store.models import SiteSetting, CustomerSuggestion

        # Customer submits suggestion via storefront endpoint
        sug_resp = self.client.post(
            reverse('store:submit_suggestion'),
            data=json.dumps({'name': 'رهف', 'topic': 'تصميم الموقع', 'message': 'موقع رائع'}),
            content_type='application/json'
        )
        self.assertEqual(sug_resp.status_code, 200)
        self.assertEqual(CustomerSuggestion.objects.count(), 1)

        # Admin updates SiteSetting and marks suggestion reviewed
        self.client.force_login(self.admin_user)
        self.client.post(reverse('dashboard:settings'), {
            'action': 'save_settings',
            'setting_commercial_reg': '9988776655',
            'setting_store_whatsapp': 'https://wa.me/966500000000',
            'setting_store_tiktok': 'https://www.tiktok.com/@yara',
            'setting_store_instagram': 'https://www.instagram.com/yara',
        })
        self.assertEqual(SiteSetting.objects.get(key='commercial_reg').value, '9988776655')
        home_resp = self.client.get(reverse('store:index'))
        self.assertContains(home_resp, '9988776655')


class DashboardPhaseGTest(TestCase):
    PNG_BYTES = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        b'\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\rIDATx\x9cc`\x00\x00\x00\x02'
        b'\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82'
    )

    def setUp(self):
        self.client = Client()
        self.customer = User.objects.create_user(username='g_cust', password='pass123456')
        self.admin_user = User.objects.create_user(username='g_admin', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)

        self.designer_user = User.objects.create_user(username='g_designer', password='pass123456')
        StaffAccount.objects.create(user=self.designer_user, role='designer', active=True)

        self.production_user = User.objects.create_user(username='g_prod', password='pass123456')
        StaffAccount.objects.create(user=self.production_user, role='production', active=True)

    def test_product_images_management_and_rbac(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from apps.store.models import Category, Product, ProductImage

        cat = Category.objects.create(name='جواكيت', slug='jackets-g')
        prod = Product.objects.create(category=cat, name='جاكيت يارا', slug='yara-g', base_price=Decimal('250.00'))

        url = reverse('dashboard:product_images', args=[prod.id])
        self.client.force_login(self.designer_user)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(url).status_code, 200)

        img = SimpleUploadedFile('test.png', self.PNG_BYTES, content_type='image/png')
        resp = self.client.post(url, {'action': 'upload', 'image': img, 'alt_text': 'صورة أمامية', 'is_main': 'on'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(ProductImage.objects.filter(product=prod, is_main=True).count(), 1)

        pi = ProductImage.objects.get(product=prod)
        self.client.post(url, {'action': 'delete', 'image_id': pi.id})
        self.assertEqual(ProductImage.objects.filter(product=prod).count(), 0)

    def test_cms_seo_marquee_and_gallery(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from apps.store.models import GalleryItem

        url = reverse('dashboard:cms')
        self.client.force_login(self.designer_user)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(url, {'action': 'save_cms', 'cms_seo_title': 'Hack'}).status_code, 403)

        self.client.force_login(self.admin_user)
        self.client.post(url, {
            'action': 'save_cms',
            'cms_seo_title': 'متجر YARA الرسمي 2026',
            'cms_seo_description': 'أفخم جاكيتات التخرج من يارا 2026',
            'cms_marquee_text_1': 'عرض التخرج الحصري',
        })
        home = self.client.get(reverse('store:index'))
        self.assertEqual(home.context['seo_title'], 'متجر YARA الرسمي 2026')
        self.assertContains(home, 'أفخم جاكيتات التخرج من يارا 2026')
        self.assertContains(home, 'عرض التخرج الحصري')

        img = SimpleUploadedFile('gal.png', self.PNG_BYTES, content_type='image/png')
        self.client.post(url, {'action': 'create_gallery_item', 'title': 'تصميم دفعة 2026', 'image': img})
        self.assertEqual(GalleryItem.objects.filter(title='تصميم دفعة 2026').count(), 1)
        gal_resp = self.client.get(reverse('store:gallery'))
        self.assertContains(gal_resp, 'تصميم دفعة 2026')

    def test_promotions_coupon_and_dynamic_shipping_flow(self):
        from apps.store.models import Category, Product
        from apps.orders.models import Cart, CartItem, Coupon
        from apps.orders.services import OrderService

        url = reverse('dashboard:promotions')
        self.client.force_login(self.admin_user)
        self.client.post(url, {
            'action': 'save_shipping',
            'shipping_local': '45.00',
            'free_shipping_threshold': '500.00',
        })
        self.client.post(url, {
            'action': 'create_coupon',
            'code': 'YARA20',
            'discount_type': 'percent',
            'discount_value': '20',
            'min_order_amount': '100',
            'max_uses': '5',
        })
        coupon = Coupon.objects.get(code='YARA20')

        cat = Category.objects.create(name='تخرج', slug='grad-g')
        prod = Product.objects.create(category=cat, name='جاكيت كلاسيك', slug='classic-g', base_price=Decimal('200.00'))

        self.client.force_login(self.customer)
        cart = Cart.objects.create(user=self.customer)
        CartItem.objects.create(cart=cart, product=prod, quantity=1, unit_price=Decimal('200.00'), total_price=Decimal('200.00'))
        self.assertEqual(cart.shipping, Decimal('45.00'))

        self.client.post(reverse('orders:apply_coupon'), {'coupon_code': 'YARA20'})
        cart.refresh_from_db()
        self.assertEqual(cart.applied_coupon, coupon)
        self.assertEqual(cart.discount_amount, Decimal('40.00'))
        self.assertEqual(cart.grand_total, Decimal('205.00'))

        order = OrderService.convert_cart_to_order(
            cart=cart,
            shipping_address={'name': 'نورة', 'phone': '0551112233', 'city': 'الرياض', 'street': 'العليا'},
            user=self.customer,
        )
        coupon.refresh_from_db()
        self.assertEqual(order.discount_amount, Decimal('40.00'))
        self.assertEqual(coupon.used_count, 1)

    def test_reports_and_group_csv_export_rbac(self):
        from apps.group_orders.models import GroupOrder, GroupOrderSlot

        reports_url = reverse('dashboard:reports')
        self.client.force_login(self.designer_user)
        self.assertEqual(self.client.get(reports_url).status_code, 403)

        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(reports_url).status_code, 200)
        csv_resp = self.client.get(reports_url + '?export=csv')
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn('text/csv', csv_resp['Content-Type'])

        group = GroupOrder.objects.create(
            leader=self.customer, title='دفعة الهندسة', planned_count=5, invite_code='ENG2026', shared_config={}
        )
        GroupOrderSlot.objects.create(group=group, position=1, student_name='أمل', size='M', is_confirmed=True)
        group_url = reverse('dashboard:group_order_detail', args=[group.id])

        self.client.force_login(self.designer_user)
        self.assertEqual(self.client.get(group_url + '?export=csv').status_code, 403)

        self.client.force_login(self.production_user)
        prod_csv = self.client.get(group_url + '?export=csv')
        self.assertEqual(prod_csv.status_code, 200)
        self.assertIn('ENG2026', prod_csv['Content-Disposition'])


class DashboardUserManagementAndCatalogTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(username='admin_u', password='pass123456')
        StaffAccount.objects.create(user=self.admin_user, role='admin', active=True)
        self.reviewer_user = User.objects.create_user(username='rev_u', password='pass123456')
        StaffAccount.objects.create(user=self.reviewer_user, role='reviewer', active=True)

    def test_create_edit_reset_password_and_delete_user(self):
        users_url = reverse('dashboard:users_list')

        # Non-admin (reviewer) cannot access users list
        self.client.force_login(self.reviewer_user)
        self.assertEqual(self.client.get(users_url).status_code, 403)

        # Admin can view users list and RBAC roles tab
        self.client.force_login(self.admin_user)
        self.assertEqual(self.client.get(users_url).status_code, 200)
        roles_resp = self.client.get(users_url + '?tab=roles')
        self.assertEqual(roles_resp.status_code, 200)
        self.assertContains(roles_resp, 'مدقق المدفوعات والطلبات')

        # Admin creates a new staff user
        resp = self.client.post(users_url, {
            'action': 'create_user',
            'username': 'new_designer',
            'first_name': 'سارة',
            'last_name': 'علي',
            'email': 'sara@example.com',
            'phone': '0501234567',
            'password': 'secret123',
            'role': 'designer',
        })
        self.assertEqual(resp.status_code, 302)
        new_user = User.objects.get(username='new_designer')
        self.assertEqual(new_user.profile.phone, '0501234567')
        self.assertEqual(new_user.staff_account.role, 'designer')

        # Admin updates profile and resets password via user_detail
        detail_url = reverse('dashboard:user_detail', args=[new_user.id])
        self.assertEqual(self.client.get(detail_url).status_code, 200)

        self.client.post(detail_url, {
            'action': 'update_profile',
            'first_name': 'نورة',
            'last_name': 'خالد',
            'email': 'noura@example.com',
            'phone': '0559998888',
            'is_active': 'on',
        })
        new_user.refresh_from_db()
        self.assertEqual(new_user.first_name, 'نورة')
        self.assertEqual(new_user.profile.phone, '0559998888')

        self.client.post(detail_url, {
            'action': 'reset_password',
            'new_password': 'newpass999',
        })
        new_user.refresh_from_db()
        self.assertTrue(new_user.check_password('newpass999'))

        # Admin cannot delete self, but can delete new_user
        self.client.post(reverse('dashboard:user_detail', args=[self.admin_user.id]), {'action': 'delete_user'})
        self.assertTrue(User.objects.filter(id=self.admin_user.id).exists())

        self.client.post(detail_url, {'action': 'delete_user'})
        self.assertFalse(User.objects.filter(id=new_user.id).exists())

    def test_catalog_update_category_and_product(self):
        from apps.store.models import Category, Product
        cat = Category.objects.create(name='أوشحة', slug='sashes')
        prod = Product.objects.create(category=cat, name='وشاح تخرج', slug='grad-sash', base_price=Decimal('90.00'))

        self.client.force_login(self.admin_user)
        catalog_url = reverse('dashboard:catalog')

        self.client.post(catalog_url, {
            'action': 'update_category',
            'category_id': cat.id,
            'name': 'أوشحة مطرزة',
            'description': 'وصف محدث',
            'is_active': 'on',
        })
        cat.refresh_from_db()
        self.assertEqual(cat.name, 'أوشحة مطرزة')

        self.client.post(catalog_url, {
            'action': 'update_product',
            'product_id': prod.id,
            'name': 'وشاح ملكي',
            'category_id': cat.id,
            'base_price': '120.00',
            'description': 'تطريز ذهبي',
            'is_published': 'on',
            'is_featured': 'on',
            'is_customizable': 'on',
        })
        prod.refresh_from_db()
        self.assertEqual(prod.name, 'وشاح ملكي')
        self.assertEqual(prod.base_price, Decimal('120.00'))
        self.assertTrue(prod.is_featured)
