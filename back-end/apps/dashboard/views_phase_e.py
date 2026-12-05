import csv
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.accounts.models import StaffAccount
from apps.orders.models import OrderStatusHistory
from apps.store.models import SiteSetting, CustomerSuggestion
from apps.store.context_processors import DEFAULT_SITE_SETTINGS
from .models import AdminAuditLog
from .permissions import (
    staff_required,
    capability_required,
    has_capability,
    record_admin_audit,
)
from .views import _base_context


# ==============================================================================
# E1: Unified Activity & Audit History
# ==============================================================================
@capability_required('activity.view')
def activity_view(request):
    q = request.GET.get('q', '').strip()
    log_type = request.GET.get('type', 'all')

    order_logs_qs = OrderStatusHistory.objects.select_related('order', 'changed_by').order_by('-created_at')
    admin_logs_qs = AdminAuditLog.objects.select_related('actor').order_by('-created_at')

    if q:
        order_filter = Q(to_status__icontains=q) | Q(notes__icontains=q) | Q(changed_by__username__icontains=q)
        if q.isdigit():
            order_filter |= Q(order__order_number=int(q))
        order_logs_qs = order_logs_qs.filter(order_filter)
        admin_logs_qs = admin_logs_qs.filter(
            Q(action__icontains=q) | Q(summary__icontains=q) | Q(target_id__icontains=q) | Q(actor__username__icontains=q)
        )

    if request.GET.get('export') == 'csv':
        if not has_capability(request.user, 'activity.export'):
            return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بتصدير سجل التدقيق.')
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="yara-audit-activity.csv"'
        writer = csv.writer(response)
        writer.writerow(['النوع', 'المعرف / الطلب', 'الإجراء / الحالة', 'المنفذ', 'التفاصيل', 'التاريخ'])
        if log_type in ('all', 'orders'):
            for h in order_logs_qs[:500]:
                writer.writerow([
                    'طلب', h.order.order_number, f'{h.from_status} -> {h.to_status}',
                    h.changed_by.username if h.changed_by else 'النظام', h.notes,
                    h.created_at.strftime('%Y-%m-%d %H:%M')
                ])
        if log_type in ('all', 'admin'):
            for a in admin_logs_qs[:500]:
                writer.writerow([
                    'إداري', a.target_id, a.action,
                    a.actor.username if a.actor else 'النظام', a.summary,
                    a.created_at.strftime('%Y-%m-%d %H:%M')
                ])
        record_admin_audit(request, action='activity.export_csv', summary='تصدير سجل النشاط والتدقيق CSV')
        return response

    order_page = Paginator(order_logs_qs, 25).get_page(request.GET.get('page')) if log_type in ('all', 'orders') else []
    admin_page = Paginator(admin_logs_qs, 25).get_page(request.GET.get('apage')) if log_type in ('all', 'admin') else []

    context = _base_context(request)
    context.update({
        'query': q,
        'log_type': log_type,
        'order_logs': order_page,
        'admin_logs': admin_page,
    })
    return render(request, 'dashboard/activity/index.html', context)


# ==============================================================================
# E2: Users & StaffAccount Role Management
# ==============================================================================
@capability_required('users.view')
@require_http_methods(["GET", "POST"])
def users_list_view(request):
    if request.method == 'POST':
        action = request.POST.get('action', '')
        target_user = get_object_or_404(User, id=request.POST.get('user_id'))

        if action == 'toggle_active':
            if not has_capability(request.user, 'users.manage'):
                return HttpResponseForbidden('غير مصرح لك بتعديل حالة المستخدمين.')
            if target_user == request.user:
                messages.error(request, 'لا يمكنكِ تعطيل حسابكِ الحالي.')
                return redirect('dashboard:users_list')
            target_user.is_active = not target_user.is_active
            target_user.save(update_fields=['is_active'])
            record_admin_audit(
                request, action='user.toggle_active', target_model='User', target_id=target_user.id,
                summary=f'تغيير تفعيل المستخدم {target_user.username} إلى {target_user.is_active}'
            )
            messages.success(request, f'تم تحديث حالة الحساب "{target_user.username}".')

        elif action == 'set_staff_role':
            if not has_capability(request.user, 'staff.manage'):
                return HttpResponseForbidden('غير مصرح لك بإدارة صلاحيات فريق العمل.')
            role = request.POST.get('role', '').strip()
            active = request.POST.get('staff_active') == 'on'
            valid_roles = {code for code, _ in StaffAccount.ROLE_CHOICES}
            if role == 'none':
                StaffAccount.objects.filter(user=target_user).update(active=False, deleted_at=timezone.now())
                record_admin_audit(
                    request, action='staff.revoke', target_model='StaffAccount', target_id=target_user.id,
                    summary=f'إلغاء صلاحيات الموظف {target_user.username}'
                )
                messages.warning(request, f'تم سحب صلاحيات الموظف من "{target_user.username}".')
            elif role in valid_roles:
                staff_obj, _ = StaffAccount.objects.get_or_create(user=target_user)
                staff_obj.role = role
                staff_obj.active = active
                staff_obj.deleted_at = None if active else timezone.now()
                staff_obj.save()
                record_admin_audit(
                    request, action='staff.role_update', target_model='StaffAccount', target_id=staff_obj.id,
                    summary=f'تعيين دور {role} (نشط={active}) للمستخدم {target_user.username}'
                )
                messages.success(request, f'تم تحديث الدور الوظيفي لـ "{target_user.username}".')

        return redirect('dashboard:users_list')

    q = request.GET.get('q', '').strip()
    filter_type = request.GET.get('filter', 'all')

    users_qs = User.objects.select_related('profile', 'staff_account').annotate(orders_count=Count('orders')).order_by('-date_joined')
    if q:
        users_qs = users_qs.filter(
            Q(username__icontains=q) | Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    if filter_type == 'staff':
        users_qs = users_qs.filter(Q(staff_account__active=True) | Q(is_superuser=True))
    elif filter_type == 'customers':
        users_qs = users_qs.filter(staff_account__isnull=True, is_superuser=False)

    page_obj = Paginator(users_qs, 20).get_page(request.GET.get('page'))

    context = _base_context(request)
    context.update({
        'page_obj': page_obj,
        'query': q,
        'filter_type': filter_type,
        'role_choices': StaffAccount.ROLE_CHOICES,
    })
    return render(request, 'dashboard/users/index.html', context)


# ==============================================================================
# E3: Dynamic SiteSettings & Customer Suggestions Inbox
# ==============================================================================
SETTING_DESCRIPTIONS = {
    'store_whatsapp': 'رابط التواصل عبر واتساب',
    'store_tiktok': 'رابط حساب تيك توك',
    'store_instagram': 'رابط حساب إنستغرام',
    'commercial_reg': 'رقم السجل التجاري',
}


@staff_required
@require_http_methods(["GET", "POST"])
def settings_view(request):
    can_settings = has_capability(request.user, 'settings.view')
    can_suggestions = has_capability(request.user, 'suggestions.view')
    if not (can_settings or can_suggestions):
        return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بعرض الإعدادات أو الاقتراحات.')

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'save_settings':
            if not has_capability(request.user, 'settings.manage'):
                return HttpResponseForbidden('غير مصرح لك بتعديل إعدادات المتجر.')
            for key in DEFAULT_SITE_SETTINGS.keys():
                val = request.POST.get(f'setting_{key}', '').strip()
                if val:
                    SiteSetting.objects.update_or_create(
                        key=key,
                        defaults={'value': val, 'description': SETTING_DESCRIPTIONS.get(key, key)}
                    )
            record_admin_audit(request, action='settings.update', target_model='SiteSetting', summary='تحديث إعدادات المتجر العامة')
            messages.success(request, 'تم حفظ إعدادات المتجر بنجاح.')

        elif action == 'toggle_suggestion':
            if not has_capability(request.user, 'settings.manage'):
                return HttpResponseForbidden('غير مصرح لك بتعديل حالة الاقتراحات.')
            sug = get_object_or_404(CustomerSuggestion, id=request.POST.get('suggestion_id'))
            sug.is_reviewed = not sug.is_reviewed
            sug.save(update_fields=['is_reviewed'])
            record_admin_audit(request, action='suggestion.toggle', target_model='CustomerSuggestion', target_id=sug.id, summary=f'تحديث مراجعة اقتراح #{sug.id}')
            messages.success(request, 'تم تحديث حالة الاقتراح.')

        return redirect('dashboard:settings')

    db_settings = {s.key: s.value for s in SiteSetting.objects.filter(key__in=DEFAULT_SITE_SETTINGS.keys())}
    setting_rows = [
        {
            'key': k,
            'label': SETTING_DESCRIPTIONS.get(k, k),
            'value': db_settings.get(k) or DEFAULT_SITE_SETTINGS[k],
        }
        for k in DEFAULT_SITE_SETTINGS.keys()
    ]

    context = _base_context(request)
    context.update({
        'can_settings': can_settings,
        'can_suggestions': can_suggestions,
        'setting_rows': setting_rows,
        'suggestions': CustomerSuggestion.objects.all()[:50] if can_suggestions else [],
    })
    return render(request, 'dashboard/settings/index.html', context)
