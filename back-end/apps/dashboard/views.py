import csv
import json
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_GET, require_http_methods
from apps.orders.models import Order, OrderItem
from apps.orders.services import OrderService
from .permissions import (
    staff_required,
    capability_required,
    get_user_staff_role,
    has_capability,
    can_transition_order_status,
    record_admin_audit,
    ROLE_CAPABILITIES,
    ROLE_LABELS,
    ORDER_TRANSITION_MATRIX,
)
from .barcode import render_qr_svg
from .services import DashboardService


_EXACT_COLOR_NAMES = {
    '#1a1a1a': 'أسود',
    '#000000': 'أسود',
    '#111111': 'أسود',
    '#10223e': 'كحلي',
    '#5a1530': 'برغندي (خمري)',
    '#1b3b2b': 'زيتي',
    '#f5f5f5': 'أبيض كريمي',
    '#ffffff': 'أبيض',
    '#fafafa': 'أبيض',
    '#d6c5ae': 'بيج',
    '#6b7280': 'رمادي',
    '#e8a5a5': 'وردي ناعم',
    '#c8a96e': 'ذهبي',
    '#d4af37': 'ذهبي',
}

_BASE_COLOR_PALETTE = [
    ((26, 26, 26), 'أسود'),
    ((255, 255, 255), 'أبيض'),
    ((245, 245, 245), 'أبيض كريمي'),
    ((107, 114, 128), 'رمادي'),
    ((16, 34, 62), 'كحلي'),
    ((37, 99, 235), 'أزرق'),
    ((27, 59, 43), 'زيتي'),
    ((34, 139, 34), 'أخضر'),
    ((90, 21, 48), 'برغندي (خمري)'),
    ((200, 30, 30), 'أحمر'),
    ((214, 197, 174), 'بيج'),
    ((120, 53, 15), 'بني'),
    ((212, 175, 55), 'ذهبي'),
    ((232, 165, 165), 'وردي'),
    ((109, 40, 217), 'بنفسجي'),
]


def _resolve_color_name(hex_val, name_val=None) -> str:
    """Return a clear Arabic color name instead of raw hex codes."""
    if isinstance(name_val, str) and name_val.strip() and not name_val.strip().startswith('#'):
        return name_val.strip()
    raw = (hex_val or name_val or '').strip().lower()
    if not raw:
        return ''
    if raw in _EXACT_COLOR_NAMES:
        return _EXACT_COLOR_NAMES[raw]
    if raw.startswith('#') and len(raw) in (4, 7):
        try:
            if len(raw) == 4:
                r, g, b = (int(raw[i] * 2, 16) for i in (1, 2, 3))
            else:
                r, g, b = int(raw[1:3], 16), int(raw[3:5], 16), int(raw[5:7], 16)
            return min(
                _BASE_COLOR_PALETTE,
                key=lambda item: (item[0][0] - r) ** 2 + (item[0][1] - g) ** 2 + (item[0][2] - b) ** 2,
            )[1]
        except ValueError:
            pass
    return str(name_val or hex_val)


def _format_custom_config(cfg) -> list:
    """Convert raw customizer JSON into clean Arabic spec items for staff & PDF views."""
    if not isinstance(cfg, dict) or not cfg:
        return []

    specs = []
    mat_map = {'cotton': 'قطن', 'leather': 'جلد', 'wool': 'صوف / جوخ', 'fleece': 'فليس', 'satin': 'ساتان', 'velvet': 'مخمل'}

    if cfg.get('draftName'):
        specs.append({'label': 'اسم التصميم', 'value': str(cfg['draftName'])})

    colors = cfg.get('colors') if isinstance(cfg.get('colors'), dict) else {}
    color_names = cfg.get('colorNames') if isinstance(cfg.get('colorNames'), dict) else {}
    part_labels = {
        'body': 'لون الجسم',
        'sleeves': 'لون الأكمام',
        'collar': 'لون الياقة',
        'cuffs': 'لون الأساور',
        'ribbing': 'الريبينج (الأطراف)',
    }
    for key, label in part_labels.items():
        hex_val = colors.get(key)
        name_val = color_names.get(key)
        if hex_val or name_val:
            specs.append({
                'label': label,
                'value': _resolve_color_name(hex_val, name_val),
                'swatch': hex_val if isinstance(hex_val, str) and hex_val.startswith('#') else '',
            })

    materials = cfg.get('materials') if isinstance(cfg.get('materials'), dict) else {}
    if materials.get('body'):
        specs.append({'label': 'خامة الجسم', 'value': mat_map.get(materials['body'], str(materials['body']))})
    if materials.get('sleeves'):
        specs.append({'label': 'خامة الأكمام', 'value': mat_map.get(materials['sleeves'], str(materials['sleeves']))})

    front = cfg.get('front') if isinstance(cfg.get('front'), dict) else {}
    if front.get('leftChest'):
        specs.append({'label': 'تطريز الصدر الأيسر', 'value': str(front['leftChest'])})
    if front.get('rightChest'):
        specs.append({'label': 'تطريز الصدر الأيمن', 'value': str(front['rightChest'])})

    back = cfg.get('back') if isinstance(cfg.get('back'), dict) else {}
    if back.get('main'):
        specs.append({'label': 'تصميم الظهر', 'value': str(back['main'])})
    back_name = back.get('name') if isinstance(back.get('name'), dict) else {}
    if back_name.get('text'):
        specs.append({
            'label': 'الاسم على الظهر',
            'value': f"{back_name['text']} (خط: {back_name.get('font', '—')} · مقاس: {back_name.get('size', '—')})",
            'swatch': back_name.get('color') if isinstance(back_name.get('color'), str) and back_name.get('color', '').startswith('#') else '',
        })
    if back.get('glitter'):
        specs.append({'label': 'تأثير جليتر', 'value': 'نعم'})

    sleeves = cfg.get('sleeves') if isinstance(cfg.get('sleeves'), dict) else {}
    side_labels = {'right': 'الكم الأيمن', 'left': 'الكم الأيسر'}
    pos_labels = {'top': 'أعلى', 'middle': 'وسط', 'bottom': 'أسفل'}
    for side_key, side_ar in side_labels.items():
        side_dict = sleeves.get(side_key) if isinstance(sleeves.get(side_key), dict) else {}
        parts = [f"{pos_labels.get(pk, pk)}: {pv}" for pk, pv in side_dict.items() if pv]
        if parts:
            specs.append({'label': side_ar, 'value': ' · '.join(parts)})

    finishing = cfg.get('finishing') if isinstance(cfg.get('finishing'), dict) else {}
    if finishing.get('size'):
        specs.append({'label': 'المقاس', 'value': str(finishing['size'])})
    if finishing.get('innerPrintEnabled') and finishing.get('innerPrint'):
        specs.append({'label': 'الطباعة الداخلية', 'value': str(finishing['innerPrint'])})
    if finishing.get('notes'):
        specs.append({'label': 'ملاحظات التصميم', 'value': str(finishing['notes'])})

    return specs


def _extract_custom_images(cfg) -> list:
    """Extract all uploaded images/patches/idea files from custom_config."""
    if not isinstance(cfg, dict) or not cfg:
        return []
    images = []
    seen = set()

    def _add(label: str, val):
        url = ''
        name = ''
        if isinstance(val, dict):
            url = val.get('url') or val.get('image_url') or ''
            name = val.get('name') or ''
        elif isinstance(val, str) and (val.startswith('/') or val.startswith('http')):
            url = val
        if url and url not in seen:
            seen.add(url)
            images.append({'label': label, 'url': url, 'name': name or label})

    front = cfg.get('front') if isinstance(cfg.get('front'), dict) else {}
    _add('شعار الصدر الأيسر', front.get('leftChest'))
    _add('شعار الصدر الأيمن', front.get('rightChest'))

    back = cfg.get('back') if isinstance(cfg.get('back'), dict) else {}
    _add('تصميم الظهر', back.get('main'))

    sleeves = cfg.get('sleeves') if isinstance(cfg.get('sleeves'), dict) else {}
    for side, side_ar in (('right', 'الكم الأيمن'), ('left', 'الكم الأيسر')):
        sd = sleeves.get(side) if isinstance(sleeves.get(side), dict) else {}
        for pos, pos_ar in (('top', 'أعلى'), ('middle', 'وسط'), ('bottom', 'أسفل')):
            _add(f'{side_ar} ({pos_ar})', sd.get(pos))

    finishing = cfg.get('finishing') if isinstance(cfg.get('finishing'), dict) else {}
    _add('صورة الطباعة الداخلية', finishing.get('innerPrintAsset'))
    for idx, f in enumerate(finishing.get('ideaFiles') or [], start=1):
        _add(f'صورة مرفقة #{idx}', f)

    return images


def _base_context(request) -> dict:
    role = get_user_staff_role(request.user)
    return {
        'staff_role': role,
        'staff_role_label': ROLE_LABELS.get(role, role),
        'staff_caps': ROLE_CAPABILITIES.get(role, set()),
        'notifications': DashboardService.get_notifications(request.user),
        'pending_payment_count': Order.objects.filter(status='payment_review').count(),
    }


@capability_required('overview.view')
def overview_view(request):
    range_key = request.GET.get('range', '30d')
    analytics = DashboardService.get_overview_analytics(range_key)
    context = _base_context(request)
    context.update({
        'range_key': analytics['range_key'],
        'stats': analytics['kpis'],
        'charts_json': json.dumps(analytics['charts'], ensure_ascii=False),
        'recent_status_logs': analytics['recent_status_logs'],
        'recent_audit_logs': analytics['recent_audit_logs'],
    })
    return render(request, 'dashboard/overview.html', context)


@capability_required('orders.view')
def orders_list_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    type_filter = request.GET.get('order_type', '').strip()

    orders_qs = DashboardService.filter_orders(query=query, status=status_filter, order_type=type_filter)

    if request.GET.get('export') == 'csv':
        if not has_capability(request.user, 'orders.export'):
            return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بتصدير الطلبات.')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="yara-orders.csv"'
        writer = csv.writer(response)
        writer.writerow(['رقم الطلب', 'المستلم', 'نوع الطلب', 'الحالة', 'المجموع الفرعي', 'الشحن', 'الإجمالي', 'التاريخ'])
        for o in orders_qs:
            writer.writerow([
                o.order_number,
                o.recipient_name,
                o.get_order_type_display(),
                o.get_status_display(),
                o.subtotal,
                o.shipping_cost,
                o.total_price,
                o.created_at.strftime('%Y-%m-%d %H:%M'),
            ])
        record_admin_audit(request, action='orders.export_csv', target_model='Order', summary=f'تصدير CSV ({orders_qs.count()} طلب)')
        return response

    paginator = Paginator(orders_qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    for order in page_obj:
        order.barcode_svg = render_qr_svg(order.order_number, size_px=44)

    context = _base_context(request)
    context.update({
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'status_choices': Order.STATUS_CHOICES,
        'type_choices': Order.ORDER_TYPE_CHOICES,
    })
    return render(request, 'dashboard/orders/list.html', context)


@capability_required('orders.view')
@require_http_methods(["GET", "POST"])
def order_detail_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    role = get_user_staff_role(request.user)
    allowed_target_statuses = ORDER_TRANSITION_MATRIX.get(role, set())

    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'verify_payment':
            if not has_capability(request.user, 'orders.verify_payment'):
                return HttpResponseForbidden('غير مصرح لك بتدقيق المدفوعات.')
            decision = request.POST.get('decision', '')
            notes = request.POST.get('notes', '').strip()
            if decision == 'approve':
                OrderService.transition_status(
                    order, 'reviewing', user=request.user,
                    notes=notes or 'تم اعتماد إشعار التحويل البنكي من لوحة التحكم.'
                )
                record_admin_audit(
                    request, action='order.payment_approved', target_model='Order',
                    target_id=order.order_number, summary=f'اعتماد الدفع للطلب #{order.order_number}'
                )
                messages.success(request, f'تم اعتماد الدفع للطلب #{order.order_number}.')
            elif decision == 'reject':
                OrderService.transition_status(
                    order, 'awaiting_payment', user=request.user,
                    notes=notes or 'تم رفض إشعار الدفع وإعادة الطلب لانتظار الدفع.'
                )
                record_admin_audit(
                    request, action='order.payment_rejected', target_model='Order',
                    target_id=order.order_number, summary=f'رفض الدفع للطلب #{order.order_number}'
                )
                messages.warning(request, f'تم رفض الإيصال وإعادة الطلب #{order.order_number} إلى انتظار الدفع.')
            return redirect('dashboard:order_detail', order_number=order.order_number)

        elif action == 'transition_status':
            new_status = request.POST.get('new_status', '').strip()
            notes = request.POST.get('notes', '').strip()
            valid_codes = {code for code, _ in Order.STATUS_CHOICES}
            if new_status not in valid_codes:
                messages.error(request, 'حالة الطلب المحددة غير صالحة.')
                return redirect('dashboard:order_detail', order_number=order.order_number)
            if not can_transition_order_status(request.user, new_status):
                return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بالانتقال إلى هذه الحالة.')
            OrderService.transition_status(order, new_status, user=request.user, notes=notes)
            record_admin_audit(
                request, action='order.status_transition', target_model='Order',
                target_id=order.order_number,
                summary=f'تغيير حالة الطلب #{order.order_number} إلى {new_status}',
                metadata={'to_status': new_status}
            )
            messages.success(request, f'تم تحديث حالة الطلب #{order.order_number} إلى {order.get_status_display()}.')
            return redirect('dashboard:order_detail', order_number=order.order_number)

        elif action == 'edit_order':
            if not has_capability(request.user, 'orders.edit'):
                return HttpResponseForbidden('غير مصرح لك بتعديل الطلبات.')
            valid_types = {code for code, _ in Order.ORDER_TYPE_CHOICES}
            new_type = request.POST.get('order_type', order.order_type).strip()
            if new_type in valid_types:
                order.order_type = new_type

            addr = dict(order.shipping_address or {})
            addr['full_name'] = request.POST.get('full_name', addr.get('full_name', '')).strip()
            addr['phone'] = request.POST.get('phone', addr.get('phone', '')).strip()
            addr['city'] = request.POST.get('city', addr.get('city', '')).strip()
            addr['district'] = request.POST.get('district', addr.get('district', '')).strip()
            addr['street'] = request.POST.get('street', addr.get('street', '')).strip()
            addr['details'] = request.POST.get('details', addr.get('details', '')).strip()
            addr['national_address'] = request.POST.get('national_address', addr.get('national_address', '')).strip()
            order.shipping_address = addr

            order.bank_sender_name = request.POST.get('bank_sender_name', order.bank_sender_name).strip()
            order.customer_notes = request.POST.get('customer_notes', order.customer_notes).strip()

            def _parse_dec(val, fallback):
                try:
                    d = Decimal(str(val).strip())
                    return d if d >= Decimal('0.00') else fallback
                except (InvalidOperation, ValueError):
                    return fallback

            order.subtotal = _parse_dec(request.POST.get('subtotal'), order.subtotal)
            order.shipping_cost = _parse_dec(request.POST.get('shipping_cost'), order.shipping_cost)
            order.discount_amount = _parse_dec(request.POST.get('discount_amount'), order.discount_amount)
            order.total_price = max(Decimal('0.00'), order.subtotal + order.shipping_cost - order.discount_amount)
            order.save()

            record_admin_audit(
                request, action='order.edited', target_model='Order',
                target_id=order.order_number,
                summary=f'تعديل بيانات الطلب #{order.order_number}'
            )
            messages.success(request, f'تم تحديث بيانات الطلب #{order.order_number} بنجاح.')
            return redirect('dashboard:order_detail', order_number=order.order_number)

        elif action == 'delete_order':
            if not has_capability(request.user, 'orders.delete'):
                return HttpResponseForbidden('غير مصرح لك بحذف الطلبات.')
            ord_num = order.order_number
            order.delete()
            record_admin_audit(
                request, action='order.deleted', target_model='Order',
                target_id=ord_num,
                summary=f'حذف الطلب #{ord_num}'
            )
            messages.success(request, f'تم حذف الطلب #{ord_num} نهائياً.')
            return redirect('dashboard:orders_list')

        elif action == 'update_tracking':
            if not has_capability(request.user, 'orders.tracking'):
                return HttpResponseForbidden('غير مصرح لك بتحديث رقم التتبع.')
            tracking_number = request.POST.get('tracking_number', '').strip()
            order.tracking_number = tracking_number
            order.save(update_fields=['tracking_number', 'updated_at'])
            record_admin_audit(
                request, action='order.tracking_updated', target_model='Order',
                target_id=order.order_number,
                summary=f'تحديث رقم التتبع للطلب #{order.order_number}: {tracking_number}'
            )
            messages.success(request, 'تم حفظ رقم التتبع بنجاح.')
            return redirect('dashboard:order_detail', order_number=order.order_number)

    allowed_status_choices = [
        (code, label) for code, label in Order.STATUS_CHOICES if code in allowed_target_statuses
    ]
    is_pdf_receipt = bool(order.payment_receipt and order.payment_receipt.name.lower().endswith('.pdf'))

    items = list(order.items.select_related('product', 'group_order').all())
    for item in items:
        item.formatted_specs = _format_custom_config(item.custom_config)
        item.uploaded_images = _extract_custom_images(item.custom_config)
        item.config_json = json.dumps(item.custom_config, ensure_ascii=False) if isinstance(item.custom_config, dict) and item.custom_config else ''

    context = _base_context(request)
    context.update({
        'order': order,
        'items': items,
        'allowed_status_choices': allowed_status_choices,
        'type_choices': Order.ORDER_TYPE_CHOICES,
        'is_pdf_receipt': is_pdf_receipt,
        'barcode_svg': render_qr_svg(order.order_number, size_px=68),
    })
    return render(request, 'dashboard/orders/detail.html', context)


@capability_required('orders.view')
def order_pdf_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    items = list(order.items.select_related('product', 'group_order').all())
    for item in items:
        item.formatted_specs = _format_custom_config(item.custom_config)
        item.uploaded_images = _extract_custom_images(item.custom_config)
        item.config_json = json.dumps(item.custom_config, ensure_ascii=False) if isinstance(item.custom_config, dict) and item.custom_config else ''
    context = {
        'order': order,
        'items': items,
        'barcode_svg': render_qr_svg(order.order_number, size_px=88, show_text=True),
    }
    return render(request, 'dashboard/orders/pdf.html', context)


@capability_required('orders.view')
def order_item_design_pdf_view(request, order_number, item_id):
    order = get_object_or_404(Order, order_number=order_number)
    item = get_object_or_404(
        OrderItem.objects.select_related('product', 'group_order'),
        id=item_id,
        order=order,
    )
    item.formatted_specs = _format_custom_config(item.custom_config)
    item.uploaded_images = _extract_custom_images(item.custom_config)
    item.config_json = (
        json.dumps(item.custom_config, ensure_ascii=False)
        if isinstance(item.custom_config, dict) and item.custom_config
        else ''
    )
    all_ids = list(order.items.order_by('id').values_list('id', flat=True))
    item_index = all_ids.index(item.id) + 1 if item.id in all_ids else 1
    context = {
        'order': order,
        'item': item,
        'item_index': item_index,
        'total_items': len(all_ids),
        'barcode_svg': render_qr_svg(order.order_number, size_px=76, show_text=True),
    }
    return render(request, 'dashboard/orders/design_pdf.html', context)


@require_GET
@staff_required
def api_global_search(request):
    query = request.GET.get('q', '')
    results = DashboardService.global_search(request.user, query)
    return JsonResponse({'results': results})


@require_GET
@staff_required
def api_notifications(request):
    data = DashboardService.get_notifications(request.user)
    return JsonResponse(data)
