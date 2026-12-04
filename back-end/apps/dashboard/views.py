from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from apps.orders.models import Order
from apps.group_orders.models import GroupOrder
from apps.store.models import Product
from .permissions import (
    staff_required,
    capability_required,
    get_user_staff_role,
    ROLE_CAPABILITIES,
    ROLE_LABELS,
)
from .services import DashboardService


@capability_required('overview.view')
def overview_view(request):
    role = get_user_staff_role(request.user)
    caps = ROLE_CAPABILITIES.get(role, set())
    notifications = DashboardService.get_notifications(request.user)

    context = {
        'staff_role': role,
        'staff_role_label': ROLE_LABELS.get(role, role),
        'staff_caps': caps,
        'notifications': notifications,
        'stats': {
            'total_orders': Order.objects.count(),
            'pending_payment_review': Order.objects.filter(status='payment_review').count(),
            'active_groups': GroupOrder.objects.filter(status__in=['open', 'locked']).count(),
            'published_products': Product.objects.filter(is_published=True).count(),
        },
    }
    return render(request, 'dashboard/overview.html', context)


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
