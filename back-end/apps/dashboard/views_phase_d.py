import csv
import os
import uuid
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

from apps.group_orders.models import GroupOrder
from apps.group_orders.services import GroupOrderService
from apps.store.models import Category, Product, ProductImage, ProductReview
from apps.customizer.models import PricingConfig, JacketColor, RibbingPattern, JacketFont, PatchLibrary, CustomUpload, JacketDraft
from apps.customizer.services import PricingEngine
from .image_utils import compress_product_image
from .permissions import (
    staff_required,
    capability_required,
    has_capability,
    record_admin_audit,
)
from .views import _base_context


# ==============================================================================
# D1: Group Orders Management
# ==============================================================================
@capability_required('group_orders.view')
def group_orders_list_view(request):
    q = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    groups_qs = GroupOrder.objects.select_related('leader').annotate(slots_count=Count('slots')).order_by('-created_at')
    if q:
        groups_qs = groups_qs.filter(
            Q(title__icontains=q) | Q(invite_code__icontains=q) | Q(leader__username__icontains=q)
        )
    if status_filter:
        groups_qs = groups_qs.filter(status=status_filter)

    paginator = Paginator(groups_qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = _base_context(request)
    context.update({
        'page_obj': page_obj,
        'query': q,
        'status_filter': status_filter,
        'status_choices': GroupOrder.STATUS_CHOICES,
    })
    return render(request, 'dashboard/group_orders/list.html', context)


@capability_required('group_orders.view')
@require_http_methods(["GET", "POST"])
def group_order_detail_view(request, group_id):
    group = get_object_or_404(GroupOrder.objects.select_related('leader'), id=group_id)

    if request.method == 'POST':
        if not has_capability(request.user, 'group_orders.manage'):
            return HttpResponseForbidden('غير مصرح لك بإدارة الدفعات الجماعية.')
        action = request.POST.get('action', '')
        if action == 'toggle_lock':
            if group.status in ['open', 'locked']:
                GroupOrderService.toggle_lock(group)
                record_admin_audit(
                    request, action='group_order.toggle_lock', target_model='GroupOrder',
                    target_id=group.id, summary=f'تغيير حالة الدفعة {group.title} إلى {group.status}'
                )
                messages.success(request, f'تم تحديث حالة الدفعة إلى: {group.get_status_display()}')
        elif action == 'cancel_group':
            if group.status != 'converted':
                group.status = 'cancelled'
                group.save(update_fields=['status', 'updated_at'])
                record_admin_audit(
                    request, action='group_order.cancel', target_model='GroupOrder',
                    target_id=group.id, summary=f'إلغاء الدفعة الجماعية {group.title}'
                )
                messages.warning(request, 'تم إلغاء الدفعة الجماعية.')
        return redirect('dashboard:group_order_detail', group_id=group.id)

    summary = GroupOrderService.calculate_group_summary(group)
    slots = group.slots.select_related('user').all()

    if request.GET.get('export') == 'csv':
        if not has_capability(request.user, 'group_orders.export'):
            return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بتصدير جدول الإنتاج.')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = f'attachment; filename="group-{group.invite_code}-production.csv"'
        writer = csv.writer(response)
        writer.writerow(['#', 'الاسم', 'الجوال', 'المقاس', 'الاسم على الظهر', 'ملاحظات', 'الحالة'])
        for slot in slots:
            writer.writerow([
                slot.position,
                slot.student_name,
                slot.student_phone or '',
                slot.size,
                slot.student_name_on_back or '',
                slot.notes or '',
                'مؤكد' if slot.is_confirmed else 'بانتظار التحديد',
            ])
        record_admin_audit(
            request, action='group_order.export_csv', target_model='GroupOrder',
            target_id=group.id, summary=f'تصدير جدول إنتاج الدفعة {group.title}'
        )
        return response

    context = _base_context(request)
    context.update({
        'group': group,
        'summary': summary,
        'slots': slots,
    })
    return render(request, 'dashboard/group_orders/detail.html', context)


# ==============================================================================
# D2: Catalog (Products & Categories) & Reviews Moderation
# ==============================================================================
@staff_required
@require_http_methods(["GET", "POST"])
def catalog_view(request):
    can_catalog = has_capability(request.user, 'catalog.view')
    can_reviews = has_capability(request.user, 'reviews.view')
    if not (can_catalog or can_reviews):
        return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بعرض الكتالوج أو التقييمات.')

    if request.method == 'POST':
        action = request.POST.get('action', '')

        # Catalog mutations (admin only)
        if action in {'create_category', 'update_category', 'toggle_category', 'delete_category', 'create_product', 'update_product', 'toggle_product', 'delete_product'}:
            if not has_capability(request.user, 'catalog.manage'):
                return HttpResponseForbidden('غير مصرح لك بتعديل المنتجات أو الفئات.')

            if action == 'create_category':
                name = request.POST.get('name', '').strip()
                slug_val = request.POST.get('slug', '').strip() or slugify(name, allow_unicode=True)
                desc = request.POST.get('description', '').strip()
                if name and slug_val:
                    cat = Category.objects.create(name=name, slug=slug_val, description=desc, is_active=True)
                    record_admin_audit(request, action='category.create', target_model='Category', target_id=cat.id, summary=f'إضافة فئة: {cat.name}')
                    messages.success(request, f'تمت إضافة الفئة "{cat.name}".')
                return redirect('/dashboard/catalog/?tab=categories')

            elif action == 'update_category':
                cat = get_object_or_404(Category, id=request.POST.get('category_id'))
                cat.name = request.POST.get('name', cat.name).strip() or cat.name
                cat.description = request.POST.get('description', cat.description).strip()
                cat.is_active = request.POST.get('is_active') == 'on'
                cat.save()
                record_admin_audit(request, action='category.update', target_model='Category', target_id=cat.id, summary=f'تحديث فئة: {cat.name}')
                messages.success(request, f'تم تحديث الفئة "{cat.name}".')
                return redirect('/dashboard/catalog/?tab=categories')

            elif action == 'toggle_category':
                cat = get_object_or_404(Category, id=request.POST.get('category_id'))
                cat.is_active = not cat.is_active
                cat.save(update_fields=['is_active'])
                record_admin_audit(request, action='category.toggle', target_model='Category', target_id=cat.id, summary=f'تبديل تفعيل الفئة {cat.name} إلى {cat.is_active}')
                messages.success(request, 'تم تحديث حالة الفئة.')
                return redirect('/dashboard/catalog/?tab=categories')

            elif action == 'delete_category':
                cat = get_object_or_404(Category, id=request.POST.get('category_id'))
                cat_name = cat.name
                cat.delete()
                record_admin_audit(request, action='category.delete', target_model='Category', target_id=request.POST.get('category_id'), summary=f'حذف فئة: {cat_name}')
                messages.warning(request, f'تم حذف الفئة "{cat_name}".')
                return redirect('/dashboard/catalog/?tab=categories')

            elif action == 'create_product':
                name = request.POST.get('name', '').strip()
                raw_slug = request.POST.get('slug', '').strip() or slugify(name, allow_unicode=True) or f'product-{uuid.uuid4().hex[:6]}'
                slug_val = raw_slug
                suffix = 2
                while Product.objects.filter(slug=slug_val).exists():
                    slug_val = f'{raw_slug}-{suffix}'
                    suffix += 1
                cat = get_object_or_404(Category, id=request.POST.get('category_id'))
                desc = request.POST.get('description', '').strip()
                try:
                    base_price = Decimal(request.POST.get('base_price', '0') or '0')
                except InvalidOperation:
                    base_price = Decimal('0.00')
                if name and slug_val:
                    prod = Product.objects.create(
                        name=name,
                        slug=slug_val,
                        category=cat,
                        description=desc or name,
                        base_price=max(Decimal('0.00'), base_price),
                        is_customizable=request.POST.get('is_customizable') == 'on',
                        is_featured=request.POST.get('is_featured') == 'on',
                        is_published=True,
                    )

                    allowed_exts = {'.png', '.jpg', '.jpeg', '.webp'}
                    has_main = False

                    main_file = request.FILES.get('main_image')
                    if main_file:
                        ext = os.path.splitext(main_file.name or '')[1].lower()
                        if ext in allowed_exts and main_file.size <= 10 * 1024 * 1024:
                            try:
                                compressed = compress_product_image(main_file)
                                ProductImage.objects.create(
                                    product=prod,
                                    image=compressed,
                                    alt_text=prod.name,
                                    is_main=True,
                                    sort_order=0,
                                )
                                has_main = True
                            except Exception:
                                pass

                    sort_idx = 1
                    for g_file in request.FILES.getlist('gallery_images'):
                        ext = os.path.splitext(g_file.name or '')[1].lower()
                        if ext in allowed_exts and g_file.size <= 10 * 1024 * 1024:
                            try:
                                compressed = compress_product_image(g_file)
                                ProductImage.objects.create(
                                    product=prod,
                                    image=compressed,
                                    alt_text=prod.name,
                                    is_main=not has_main,
                                    sort_order=sort_idx,
                                )
                                has_main = True
                                sort_idx += 1
                            except Exception:
                                pass

                    existing_ids = request.POST.getlist('existing_image_ids')
                    if existing_ids:
                        existing_imgs = ProductImage.objects.filter(
                            id__in=existing_ids,
                            product__category=cat,
                        ).order_by('sort_order', 'id')
                        for src_img in existing_imgs:
                            ProductImage.objects.create(
                                product=prod,
                                image=src_img.image,
                                alt_text=src_img.alt_text or prod.name,
                                is_main=not has_main,
                                sort_order=sort_idx,
                            )
                            has_main = True
                            sort_idx += 1

                    record_admin_audit(request, action='product.create', target_model='Product', target_id=prod.id, summary=f'إضافة منتج: {prod.name}')
                    messages.success(request, f'تمت إضافة المنتج "{prod.name}".')
                    return redirect(f'/dashboard/catalog/?tab=products&created_product={prod.id}')

            elif action == 'update_product':
                prod = get_object_or_404(Product, id=request.POST.get('product_id'))
                prod.name = request.POST.get('name', prod.name).strip() or prod.name
                cat_id = request.POST.get('category_id')
                if cat_id:
                    prod.category = get_object_or_404(Category, id=cat_id)
                if 'description' in request.POST:
                    prod.description = request.POST.get('description', '').strip() or prod.description
                try:
                    prod.base_price = max(Decimal('0.00'), Decimal(request.POST.get('base_price', str(prod.base_price))))
                except InvalidOperation:
                    pass
                prod.is_published = request.POST.get('is_published') == 'on'
                prod.is_featured = request.POST.get('is_featured') == 'on'
                prod.is_customizable = request.POST.get('is_customizable') == 'on'
                prod.save()
                record_admin_audit(request, action='product.update', target_model='Product', target_id=prod.id, summary=f'تحديث المنتج: {prod.name}')
                messages.success(request, f'تم تحديث "{prod.name}".')

            elif action == 'toggle_product':
                prod = get_object_or_404(Product, id=request.POST.get('product_id'))
                prod.is_published = not prod.is_published
                prod.save(update_fields=['is_published', 'updated_at'])
                record_admin_audit(request, action='product.toggle', target_model='Product', target_id=prod.id, summary=f'تغيير نشر {prod.name} إلى {prod.is_published}')
                messages.success(request, 'تم تحديث حالة نشر المنتج.')

            elif action == 'delete_product':
                prod = get_object_or_404(Product, id=request.POST.get('product_id'))
                prod_name = prod.name
                prod.delete()
                record_admin_audit(request, action='product.delete', target_model='Product', target_id=request.POST.get('product_id'), summary=f'حذف منتج: {prod_name}')
                messages.warning(request, f'تم حذف المنتج "{prod_name}".')

        # Review moderation (admin / reviewer)
        elif action == 'moderate_review':
            if not has_capability(request.user, 'reviews.moderate'):
                return HttpResponseForbidden('غير مصرح لك بإدارة التقييمات.')
            review = get_object_or_404(ProductReview, id=request.POST.get('review_id'))
            decision = request.POST.get('decision', '')
            if decision == 'approve':
                review.is_approved = True
                review.save(update_fields=['is_approved'])
                record_admin_audit(request, action='review.approve', target_model='ProductReview', target_id=review.id, summary=f'اعتماد تقييم #{review.id}')
                messages.success(request, 'تم اعتماد التقييم.')
            elif decision == 'unapprove':
                review.is_approved = False
                review.save(update_fields=['is_approved'])
                record_admin_audit(request, action='review.unapprove', target_model='ProductReview', target_id=review.id, summary=f'إخفاء تقييم #{review.id}')
                messages.info(request, 'تم إخفاء التقييم.')
            elif decision == 'delete':
                rid = review.id
                review.delete()
                record_admin_audit(request, action='review.delete', target_model='ProductReview', target_id=rid, summary=f'حذف تقييم #{rid}')
                messages.warning(request, 'تم حذف التقييم.')

        return redirect('dashboard:catalog')

    tab = request.GET.get('tab', 'products')
    if tab == 'reviews':
        return redirect('dashboard:reviews')
    created_product_obj = None
    existing_category_images = []
    if can_catalog:
        created_id = request.GET.get('created_product', '').strip()
        if created_id.isdigit():
            created_product_obj = Product.objects.select_related('category').prefetch_related('images').filter(id=int(created_id)).first()
        seen_cat_imgs = set()
        for p_img in ProductImage.objects.select_related('product', 'product__category').order_by('product__category_id', '-is_main', 'sort_order', 'id'):
            if not p_img.image:
                continue
            key = (p_img.product.category_id, p_img.image.name)
            if key not in seen_cat_imgs:
                seen_cat_imgs.add(key)
                existing_category_images.append(p_img)

    context = _base_context(request)
    context.update({
        'active_tab': tab,
        'can_catalog': can_catalog,
        'categories': Category.objects.annotate(product_count=Count('products')).order_by('sort_order', 'id') if can_catalog else [],
        'products': Product.objects.select_related('category').prefetch_related('images').order_by('sort_order', '-created_at') if can_catalog else [],
        'existing_category_images': existing_category_images,
        'created_product_obj': created_product_obj,
    })
    return render(request, 'dashboard/catalog/index.html', context)


@capability_required('reviews.view')
@require_http_methods(["GET", "POST"])
def reviews_view(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'moderate_review':
            if not has_capability(request.user, 'reviews.moderate'):
                return HttpResponseForbidden('غير مصرح لك بإدارة التقييمات.')
            review = get_object_or_404(ProductReview, id=request.POST.get('review_id'))
            decision = request.POST.get('decision', '')
            if decision == 'approve':
                review.is_approved = True
                review.save(update_fields=['is_approved'])
                record_admin_audit(request, action='review.approve', target_model='ProductReview', target_id=review.id, summary=f'اعتماد تقييم #{review.id}')
                messages.success(request, 'تم اعتماد التقييم.')
            elif decision == 'unapprove':
                review.is_approved = False
                review.save(update_fields=['is_approved'])
                record_admin_audit(request, action='review.unapprove', target_model='ProductReview', target_id=review.id, summary=f'إخفاء تقييم #{review.id}')
                messages.info(request, 'تم إخفاء التقييم.')
            elif decision == 'delete':
                rid = review.id
                review.delete()
                record_admin_audit(request, action='review.delete', target_model='ProductReview', target_id=rid, summary=f'حذف تقييم #{rid}')
                messages.warning(request, 'تم حذف التقييم.')
        return redirect('dashboard:reviews')

    status_filter = request.GET.get('status', 'all').strip()
    q = request.GET.get('q', '').strip()

    reviews_qs = ProductReview.objects.select_related('product').order_by('-created_at')
    total_count = reviews_qs.count()
    approved_count = reviews_qs.filter(is_approved=True).count()
    pending_count = total_count - approved_count

    if status_filter == 'approved':
        reviews_qs = reviews_qs.filter(is_approved=True)
    elif status_filter == 'pending':
        reviews_qs = reviews_qs.filter(is_approved=False)

    if q:
        reviews_qs = reviews_qs.filter(
            Q(author_name__icontains=q)
            | Q(comment__icontains=q)
            | Q(product__name__icontains=q)
        )

    context = _base_context(request)
    context.update({
        'reviews': reviews_qs,
        'status_filter': status_filter,
        'q': q,
        'total_count': total_count,
        'approved_count': approved_count,
        'pending_count': pending_count,
    })
    return render(request, 'dashboard/reviews/index.html', context)


# ==============================================================================
# D3: Customizer Pricing Matrix & Assets CRUD
# ==============================================================================
@capability_required('customizer.view')
@require_http_methods(["GET", "POST"])
def customizer_manage_view(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'update_pricing':
            if not has_capability(request.user, 'customizer.pricing'):
                return HttpResponseForbidden('غير مصرح لك بتعديل مصفوفة التسعير.')
            updated_keys = []
            for key, default_val in PricingEngine.DEFAULT_CONFIG.items():
                raw_val = request.POST.get(f'price_{key}')
                if raw_val is not None:
                    try:
                        val = max(Decimal('0.00'), Decimal(raw_val))
                        PricingConfig.objects.update_or_create(
                            key=key,
                            defaults={'value': val, 'description': request.POST.get(f'desc_{key}', key).strip() or key}
                        )
                        updated_keys.append(key)
                    except InvalidOperation:
                        pass
            record_admin_audit(
                request, action='pricing.update', target_model='PricingConfig',
                summary=f'تحديث مصفوفة الأسعار ({len(updated_keys)} بند)'
            )
            messages.success(request, 'تم تحديث مصفوفة الأسعار بنجاح.')

        elif action in {'create_color', 'toggle_color', 'delete_color', 'create_ribbing', 'toggle_ribbing', 'delete_ribbing', 'create_font', 'toggle_font', 'create_patch', 'toggle_patch', 'delete_patch', 'delete_upload'}:
            if not has_capability(request.user, 'customizer.assets'):
                return HttpResponseForbidden('غير مصرح لك بتعديل أصول المصمم.')

            if action == 'create_color':
                name = request.POST.get('name', '').strip()
                hex_code = request.POST.get('hex', '#1a1a1a').strip()
                material = request.POST.get('material', 'cotton')
                if name and hex_code:
                    c = JacketColor.objects.create(name=name, hex=hex_code, material=material, is_active=True)
                    record_admin_audit(request, action='customizer.color_create', target_model='JacketColor', target_id=c.id, summary=f'إضافة لون {c.name}')
                    messages.success(request, f'تمت إضافة اللون "{c.name}".')

            elif action == 'toggle_color':
                c = get_object_or_404(JacketColor, id=request.POST.get('color_id'))
                c.is_active = not c.is_active
                c.save(update_fields=['is_active'])
                record_admin_audit(request, action='customizer.color_toggle', target_model='JacketColor', target_id=c.id, summary=f'تبديل اللون {c.name}')
                messages.success(request, 'تم تحديث حالة اللون.')

            elif action == 'delete_color':
                c = get_object_or_404(JacketColor, id=request.POST.get('color_id'))
                cname = c.name
                c.delete()
                record_admin_audit(request, action='customizer.color_delete', target_model='JacketColor', target_id=request.POST.get('color_id'), summary=f'حذف اللون {cname}')
                messages.warning(request, 'تم حذف اللون.')

            elif action == 'create_ribbing':
                name = request.POST.get('name', '').strip()
                if name:
                    r = RibbingPattern.objects.create(
                        name=name,
                        collar_hex=request.POST.get('collar_hex', '#1a1a1a'),
                        cuffs_hex=request.POST.get('cuffs_hex', '#1a1a1a'),
                        accent_hex=request.POST.get('accent_hex', '#ffffff'),
                        is_active=True,
                    )
                    record_admin_audit(request, action='customizer.ribbing_create', target_model='RibbingPattern', target_id=r.id, summary=f'إضافة نمط مطاط {r.name}')
                    messages.success(request, f'تمت إضافة نمط "{r.name}".')

            elif action == 'toggle_ribbing':
                r = get_object_or_404(RibbingPattern, id=request.POST.get('ribbing_id'))
                r.is_active = not r.is_active
                r.save(update_fields=['is_active'])
                messages.success(request, 'تم تحديث نمط المطاط.')

            elif action == 'delete_ribbing':
                r = get_object_or_404(RibbingPattern, id=request.POST.get('ribbing_id'))
                r.delete()
                messages.warning(request, 'تم حذف نمط المطاط.')

            elif action == 'create_font':
                name = request.POST.get('name', '').strip()
                family = request.POST.get('font_family', '').strip()
                if name and family:
                    f = JacketFont.objects.create(
                        name=name,
                        font_family=family,
                        is_arabic=request.POST.get('is_arabic') == 'on',
                        is_active=True,
                    )
                    record_admin_audit(request, action='customizer.font_create', target_model='JacketFont', target_id=f.id, summary=f'إضافة خط {f.name}')
                    messages.success(request, f'تمت إضافة الخط "{f.name}".')

            elif action == 'toggle_font':
                f = get_object_or_404(JacketFont, id=request.POST.get('font_id'))
                f.is_active = not f.is_active
                f.save(update_fields=['is_active'])
                messages.success(request, 'تم تحديث حالة الخط.')

            elif action == 'create_patch':
                name = request.POST.get('name', '').strip()
                category = request.POST.get('category', 'symbols')
                img = request.FILES.get('image')
                if name and img:
                    p = PatchLibrary.objects.create(name=name, category=category, image=img, is_active=True)
                    record_admin_audit(request, action='customizer.patch_create', target_model='PatchLibrary', target_id=p.id, summary=f'إضافة باتش {p.name}')
                    messages.success(request, f'تمت إضافة الباتش "{p.name}".')

            elif action == 'toggle_patch':
                p = get_object_or_404(PatchLibrary, id=request.POST.get('patch_id'))
                p.is_active = not p.is_active
                p.save(update_fields=['is_active'])
                messages.success(request, 'تم تحديث حالة الباتش.')

            elif action == 'delete_patch':
                p = get_object_or_404(PatchLibrary, id=request.POST.get('patch_id'))
                p.delete()
                messages.warning(request, 'تم حذف الباتش.')

            elif action == 'delete_upload':
                u = get_object_or_404(CustomUpload, id=request.POST.get('upload_id'))
                uid = u.id
                u.delete()
                record_admin_audit(request, action='customizer.upload_delete', target_model='CustomUpload', target_id=uid, summary=f'حذف ملف تصميم مخصص #{uid}')
                messages.warning(request, 'تم حذف الملف المرفوع.')

        return redirect('dashboard:customizer_manage')

    matrix = PricingEngine.get_pricing_matrix()
    db_pricing = {item.key: item for item in PricingConfig.objects.all()}
    pricing_rows = [
        {
            'key': key,
            'value': matrix[key],
            'description': db_pricing[key].description if key in db_pricing else key,
        }
        for key in PricingEngine.DEFAULT_CONFIG.keys()
    ]

    context = _base_context(request)
    context.update({
        'pricing_rows': pricing_rows,
        'colors': JacketColor.objects.all(),
        'ribbings': RibbingPattern.objects.all(),
        'fonts': JacketFont.objects.all(),
        'patches': PatchLibrary.objects.all(),
        'patch_categories': PatchLibrary.CATEGORY_CHOICES,
        'custom_uploads': CustomUpload.objects.select_related('user').order_by('-created_at')[:30],
        'jacket_drafts': JacketDraft.objects.select_related('user').order_by('-updated_at')[:30],
    })
    return render(request, 'dashboard/customizer/index.html', context)
