import csv
import os
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_http_methods

from apps.store.models import Product, ProductImage, SiteSetting, GalleryItem
from apps.store.context_processors import DEFAULT_SITE_SETTINGS
from apps.orders.models import Order, Coupon
from apps.customizer.models import PricingConfig
from .permissions import (
    staff_required,
    capability_required,
    has_capability,
    record_admin_audit,
)
from .views import _base_context
from .image_utils import compress_product_image

ALLOWED_IMG_EXTS = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_IMG_SIZE = 5 * 1024 * 1024  # 5 MB

CMS_KEYS = [
    ('seo_title', 'عنوان الموقع (SEO Title)'),
    ('seo_description', 'وصف الموقع (Meta Description)'),
    ('marquee_text_1', 'نص الشريط العلوي ١'),
    ('marquee_text_2', 'نص الشريط العلوي ٢'),
    ('marquee_text_3', 'نص الشريط العلوي ٣'),
    ('bank_name', 'اسم البنك المعتمد'),
    ('bank_account_name', 'اسم المستفيد للحساب البنكي'),
    ('bank_iban', 'رقم الآيبان (IBAN)'),
    ('bank_account_number', 'رقم الحساب البنكي'),
]


# ==============================================================================
# G1: Product Images Gallery Management
# ==============================================================================
@capability_required('catalog.manage')
@require_http_methods(["GET", "POST"])
def product_images_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'upload':
            img = request.FILES.get('image')
            alt_text = request.POST.get('alt_text', '').strip() or product.name
            is_main = request.POST.get('is_main') == 'on'
            if not img:
                messages.error(request, 'يرجى اختيار صورة.')
            else:
                ext = os.path.splitext(img.name or '')[1].lower()
                if ext not in ALLOWED_IMG_EXTS or img.size > MAX_IMG_SIZE:
                    messages.error(request, 'صيغة غير مدعومة أو الحجم يتجاوز 5MB.')
                else:
                    if is_main:
                        product.images.update(is_main=False)
                    try:
                        compressed = compress_product_image(img)
                    except Exception:
                        compressed = img
                    pi = ProductImage.objects.create(product=product, image=compressed, alt_text=alt_text, is_main=is_main)
                    record_admin_audit(request, action='product.image_add', target_model='ProductImage', target_id=pi.id, summary=f'إضافة صورة للمنتج {product.name}')
                    messages.success(request, 'تمت إضافة الصورة بنجاح.')

        elif action == 'set_main':
            pi = get_object_or_404(ProductImage, id=request.POST.get('image_id'), product=product)
            product.images.update(is_main=False)
            pi.is_main = True
            pi.save(update_fields=['is_main'])
            record_admin_audit(request, action='product.image_main', target_model='ProductImage', target_id=pi.id, summary=f'تعيين صورة رئيسية للمنتج {product.name}')
            messages.success(request, 'تم تعيين الصورة الرئيسية.')

        elif action == 'delete':
            pi = get_object_or_404(ProductImage, id=request.POST.get('image_id'), product=product)
            pi_id = pi.id
            pi.delete()
            record_admin_audit(request, action='product.image_delete', target_model='ProductImage', target_id=pi_id, summary=f'حذف صورة من المنتج {product.name}')
            messages.warning(request, 'تم حذف الصورة.')

        return redirect('dashboard:product_images', product_id=product.id)

    context = _base_context(request)
    context.update({
        'product': product,
        'images': product.images.all(),
    })
    return render(request, 'dashboard/catalog/product_images.html', context)


# ==============================================================================
# G2: Website Content, Gallery, Marquee, SEO & Bank Info CMS
# ==============================================================================
@capability_required('cms.view')
@require_http_methods(["GET", "POST"])
def cms_view(request):
    if request.method == 'POST':
        if not has_capability(request.user, 'cms.manage'):
            return HttpResponseForbidden('غير مصرح لك بتعديل محتوى الموقع.')
        action = request.POST.get('action', '')

        if action == 'save_cms':
            for key, label in CMS_KEYS:
                val = request.POST.get(f'cms_{key}', '').strip()
                if val:
                    SiteSetting.objects.update_or_create(key=key, defaults={'value': val, 'description': label})
            record_admin_audit(request, action='cms.update', target_model='SiteSetting', summary='تحديث محتوى الموقع والـ SEO ومعلومات البنك')
            messages.success(request, 'تم حفظ إعدادات المحتوى والـ SEO ومعلومات البنك.')

        elif action == 'create_gallery_item':
            title = request.POST.get('title', '').strip()
            img = request.FILES.get('image')
            if title and img:
                ext = os.path.splitext(img.name or '')[1].lower()
                if ext not in ALLOWED_IMG_EXTS or img.size > MAX_IMG_SIZE:
                    messages.error(request, 'صيغة غير مدعومة أو الحجم يتجاوز 5MB.')
                else:
                    gi = GalleryItem.objects.create(title=title, image=img, is_active=True)
                    record_admin_audit(request, action='gallery.create', target_model='GalleryItem', target_id=gi.id, summary=f'إضافة صورة للمعرض: {gi.title}')
                    messages.success(request, 'تمت إضافة الصورة للمعرض.')

        elif action == 'toggle_gallery_item':
            gi = get_object_or_404(GalleryItem, id=request.POST.get('item_id'))
            gi.is_active = not gi.is_active
            gi.save(update_fields=['is_active'])
            messages.success(request, 'تم تحديث حالة الصورة.')

        elif action == 'delete_gallery_item':
            gi = get_object_or_404(GalleryItem, id=request.POST.get('item_id'))
            gi_title = gi.title
            gi.delete()
            record_admin_audit(request, action='gallery.delete', target_model='GalleryItem', summary=f'حذف صورة معرض: {gi_title}')
            messages.warning(request, 'تم حذف الصورة من المعرض.')

        return redirect('dashboard:cms')

    db_settings = {s.key: s.value for s in SiteSetting.objects.filter(key__in=[k for k, _ in CMS_KEYS])}
    cms_rows = [
        {'key': k, 'label': label, 'value': db_settings.get(k) or DEFAULT_SITE_SETTINGS.get(k, '')}
        for k, label in CMS_KEYS
    ]
    context = _base_context(request)
    context.update({
        'cms_rows': cms_rows,
        'gallery_items': GalleryItem.objects.all(),
    })
    return render(request, 'dashboard/cms/index.html', context)


# ==============================================================================
# G3: Coupons / Promotions & Dynamic Shipping Management
# ==============================================================================
@staff_required
@require_http_methods(["GET", "POST"])
def promotions_view(request):
    if not (has_capability(request.user, 'coupons.manage') or has_capability(request.user, 'shipping.manage')):
        return HttpResponseForbidden('غير مصرح لك بإدارة الكوبونات والشحن.')

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'save_shipping':
            if not has_capability(request.user, 'shipping.manage'):
                return HttpResponseForbidden('غير مصرح لك بتعديل الشحن.')
            try:
                rate = max(Decimal('0.00'), Decimal(request.POST.get('shipping_local', '30')))
                PricingConfig.objects.update_or_create(
                    key='shipping_local',
                    defaults={'value': rate, 'description': 'تكلفة الشحن المحلي القياسي'}
                )
                threshold = max(Decimal('0.00'), Decimal(request.POST.get('free_shipping_threshold', '0') or '0'))
                SiteSetting.objects.update_or_create(
                    key='free_shipping_threshold',
                    defaults={'value': str(threshold), 'description': 'الحد الأدنى للشحن المجاني (0 = معطل)'}
                )
                record_admin_audit(request, action='shipping.update', summary=f'تحديث الشحن: {rate} ر.س، الحد المجاني: {threshold}')
                messages.success(request, 'تم تحديث إعدادات الشحن بنجاح.')
            except InvalidOperation:
                messages.error(request, 'قيم الشحن غير صالحة.')

        elif action == 'create_coupon':
            if not has_capability(request.user, 'coupons.manage'):
                return HttpResponseForbidden('غير مصرح لك بإدارة الكوبونات.')
            code = request.POST.get('code', '').strip().upper()
            dtype = request.POST.get('discount_type', 'percent')
            try:
                dval = max(Decimal('0.01'), Decimal(request.POST.get('discount_value', '10')))
                min_amt = max(Decimal('0.00'), Decimal(request.POST.get('min_order_amount', '0') or '0'))
                max_uses = max(0, int(request.POST.get('max_uses', '0') or '0'))
            except (InvalidOperation, ValueError):
                messages.error(request, 'بيانات الكوبون غير صالحة.')
                return redirect('dashboard:promotions')
            exp_raw = request.POST.get('expires_at', '').strip()
            exp_dt = parse_datetime(exp_raw) if exp_raw else None
            if code:
                c = Coupon.objects.create(
                    code=code, discount_type=dtype, discount_value=dval,
                    min_order_amount=min_amt, max_uses=max_uses, expires_at=exp_dt, is_active=True
                )
                record_admin_audit(request, action='coupon.create', target_model='Coupon', target_id=c.id, summary=f'إنشاء كوبون {c.code}')
                messages.success(request, f'تم إنشاء الكوبون "{c.code}".')

        elif action == 'toggle_coupon':
            c = get_object_or_404(Coupon, id=request.POST.get('coupon_id'))
            c.is_active = not c.is_active
            c.save(update_fields=['is_active'])
            record_admin_audit(request, action='coupon.toggle', target_model='Coupon', target_id=c.id, summary=f'تبديل كوبون {c.code}')
            messages.success(request, 'تم تحديث حالة الكوبون.')

        elif action == 'delete_coupon':
            c = get_object_or_404(Coupon, id=request.POST.get('coupon_id'))
            code_str = c.code
            c.delete()
            record_admin_audit(request, action='coupon.delete', summary=f'حذف كوبون {code_str}')
            messages.warning(request, f'تم حذف الكوبون "{code_str}".')

        return redirect('dashboard:promotions')

    ship_cfg = PricingConfig.objects.filter(key='shipping_local').first()
    thresh_cfg = SiteSetting.objects.filter(key='free_shipping_threshold').first()
    context = _base_context(request)
    context.update({
        'shipping_local': ship_cfg.value if ship_cfg else Decimal('30.00'),
        'free_shipping_threshold': thresh_cfg.value if thresh_cfg else '0',
        'coupons': Coupon.objects.all(),
        'discount_types': Coupon.DISCOUNT_TYPES,
    })
    return render(request, 'dashboard/promotions/index.html', context)


# ==============================================================================
# G4: Financial Reports & Exports
# ==============================================================================
@capability_required('reports.view')
def reports_view(request):
    valid_orders = Order.objects.exclude(status__in=['cancelled', 'returned'])
    totals = valid_orders.aggregate(
        gross_revenue=Sum('total_price'),
        subtotal_sum=Sum('subtotal'),
        shipping_sum=Sum('shipping_cost'),
        discount_sum=Sum('discount_amount'),
        orders_count=Count('id'),
    )
    cancelled_agg = Order.objects.filter(status__in=['cancelled', 'returned']).aggregate(
        total=Sum('total_price'),
        count=Count('id'),
    )
    type_labels = dict(Order.ORDER_TYPE_CHOICES)
    by_type = [
        {
            'type': type_labels.get(row['order_type'], row['order_type']),
            'count': row['count'],
            'revenue': row['revenue'] or Decimal('0.00'),
        }
        for row in valid_orders.values('order_type').annotate(count=Count('id'), revenue=Sum('total_price')).order_by('-revenue')
    ]

    if request.GET.get('export') == 'csv':
        if not has_capability(request.user, 'reports.export'):
            return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بتصدير التقارير المالية.')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="yara-financial-report.csv"'
        writer = csv.writer(response)
        writer.writerow(['نوع الطلب', 'عدد الطلبات', 'إجمالي الإيرادات (ر.س)'])
        for r in by_type:
            writer.writerow([r['type'], r['count'], r['revenue']])
        record_admin_audit(request, action='reports.export_csv', summary='تصدير التقرير المالي CSV')
        return response

    context = _base_context(request)
    context.update({
        'totals': {k: (v or Decimal('0.00')) if k != 'orders_count' else (v or 0) for k, v in totals.items()},
        'cancelled_total': cancelled_agg['total'] or Decimal('0.00'),
        'cancelled_count': cancelled_agg['count'] or 0,
        'by_type': by_type,
    })
    return render(request, 'dashboard/reports/index.html', context)
