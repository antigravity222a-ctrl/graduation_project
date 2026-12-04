import csv
import json
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_GET, require_http_methods
from apps.orders.models import Order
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
from .services import DashboardService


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

    context = _base_context(request)
    context.update({
        'order': order,
        'items': order.items.select_related('product', 'group_order').all(),
        'history_logs': order.history_logs.select_related('changed_by').all(),
        'allowed_status_choices': allowed_status_choices,
        'is_pdf_receipt': is_pdf_receipt,
    })
    return render(request, 'dashboard/orders/detail.html', context)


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
