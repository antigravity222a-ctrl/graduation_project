from functools import wraps
from django.shortcuts import redirect
from django.http import JsonResponse, HttpResponseForbidden
from django.urls import reverse
from .models import AdminAuditLog

ALL_ORDER_STATUSES = {
    'awaiting_payment', 'payment_review', 'reviewing', 'designing',
    'awaiting_assignment', 'producing', 'awaiting_revision', 'prepared',
    'awaiting_packaging', 'shipping_in_progress', 'awaiting_shipping',
    'shipped', 'completed', 'cancelled', 'returned',
}

ROLE_CAPABILITIES = {
    'admin': {
        'overview.view',
        'orders.view', 'orders.verify_payment', 'orders.transition', 'orders.tracking', 'orders.export', 'orders.edit', 'orders.delete',
        'group_orders.view', 'group_orders.manage', 'group_orders.export',
        'catalog.view', 'catalog.manage',
        'reviews.view', 'reviews.moderate',
        'customizer.view', 'customizer.assets', 'customizer.pricing',
        'cms.view', 'cms.manage',
        'coupons.manage', 'shipping.manage',
        'reports.view', 'reports.export',
        'activity.view', 'activity.export',
        'users.view', 'users.manage', 'staff.manage',
        'settings.view', 'settings.manage', 'suggestions.view',
    },
    'reviewer': {
        'overview.view',
        'orders.view', 'orders.verify_payment', 'orders.transition',
        'group_orders.view',
        'reviews.view', 'reviews.moderate',
        'reports.view',
        'activity.view',
        'suggestions.view',
    },
    'designer': {
        'overview.view',
        'orders.view', 'orders.transition',
        'group_orders.view',
        'customizer.view', 'customizer.assets',
        'cms.view',
        'activity.view',
    },
    'production': {
        'overview.view',
        'orders.view', 'orders.transition', 'orders.tracking',
        'group_orders.view', 'group_orders.export',
        'activity.view',
    },
}

ORDER_TRANSITION_MATRIX = {
    'admin': ALL_ORDER_STATUSES,
    'reviewer': {'reviewing', 'cancelled'},
    'designer': {'designing', 'awaiting_assignment', 'awaiting_revision'},
    'production': {
        'producing', 'prepared', 'awaiting_packaging',
        'shipping_in_progress', 'awaiting_shipping', 'shipped', 'completed',
    },
}

ROLE_LABELS = {
    'admin': 'مدير النظام',
    'reviewer': 'مدقق المدفوعات والطلبات',
    'designer': 'فريق التصميم والتطريز',
    'production': 'فريق الإنتاج والتجهيز',
}


def get_user_staff_role(user):
    """Return active StaffAccount role ('admin'|'reviewer'|'designer'|'production') or None."""
    if not user or not user.is_authenticated or not user.is_active:
        return None
    if user.is_superuser:
        return 'admin'
    staff = getattr(user, 'staff_account', None)
    if staff and staff.active and staff.deleted_at is None:
        return staff.role
    if user.is_staff:
        return 'admin'
    return None


def has_capability(user, capability: str) -> bool:
    role = get_user_staff_role(user)
    if not role:
        return False
    return capability in ROLE_CAPABILITIES.get(role, set())


def can_transition_order_status(user, to_status: str) -> bool:
    role = get_user_staff_role(user)
    if not role:
        return False
    return to_status in ORDER_TRANSITION_MATRIX.get(role, set())


def _is_ajax(request) -> bool:
    return (
        request.headers.get('x-requested-with') == 'XMLHttpRequest'
        or 'application/json' in request.headers.get('accept', '')
    )


def staff_required(view_func):
    """Require authenticated active staff member; returns 401/403 JSON for AJAX."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if _is_ajax(request):
                return JsonResponse({'success': False, 'error': 'يجب تسجيل الدخول أولاً.'}, status=401)
            return redirect(f"{reverse('accounts:login')}?next={request.get_full_path()}")
        if not get_user_staff_role(request.user):
            if _is_ajax(request):
                return JsonResponse({'success': False, 'error': 'غير مصرح بالوصول إلى لوحة التحكم.'}, status=403)
            return HttpResponseForbidden('غير مصرح بالوصول إلى لوحة تحكم الموظفين.')
        return view_func(request, *args, **kwargs)
    return _wrapped


def capability_required(capability: str):
    """Require a specific RBAC capability in addition to active staff membership."""
    def decorator(view_func):
        @wraps(view_func)
        @staff_required
        def _wrapped(request, *args, **kwargs):
            if not has_capability(request.user, capability):
                if _is_ajax(request):
                    return JsonResponse({'success': False, 'error': 'صلاحيات دورك الوظيفي لا تسمح بهذا الإجراء.'}, status=403)
                return HttpResponseForbidden('صلاحيات دورك الوظيفي لا تسمح بهذا الإجراء.')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def get_client_ip(request):
    if not request:
        return None
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def record_admin_audit(request, action: str, target_model: str = '', target_id: str = '', summary: str = '', metadata: dict = None):
    """Record an administrative action in AdminAuditLog."""
    actor = request.user if (request and request.user.is_authenticated) else None
    AdminAuditLog.objects.create(
        actor=actor,
        action=action,
        target_model=target_model,
        target_id=str(target_id or ''),
        summary=summary,
        metadata=metadata or {},
        ip_address=get_client_ip(request),
    )
