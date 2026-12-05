from datetime import timedelta
from decimal import Decimal
from django.db.models import Q, Sum, Count
from django.db.models.functions import TruncDate
from django.urls import reverse
from django.utils import timezone
from apps.orders.models import Order, OrderStatusHistory
from apps.store.models import Product, ProductReview
from apps.group_orders.models import GroupOrder
from apps.accounts.models import User
from .models import AdminAuditLog
from .permissions import has_capability, get_user_staff_role


class DashboardService:
    """Role-scoped services for Dashboard search, notifications, and shell context."""

    @classmethod
    def global_search(cls, user, query: str, limit: int = 5) -> list:
        q = (query or '').strip()
        if not q:
            return []

        results = []

        # 1. Orders (all staff roles with orders.view)
        if has_capability(user, 'orders.view'):
            order_filter = Q(bank_sender_name__icontains=q) | Q(tracking_number__icontains=q)
            if q.isdigit():
                order_filter |= Q(order_number=int(q))
            for o in Order.objects.filter(order_filter).order_by('-created_at')[:limit]:
                results.append({
                    'type': 'order',
                    'type_label': 'طلب',
                    'title': f"طلب #{o.order_number}",
                    'subtitle': f"{o.recipient_name} · {o.get_status_display()}",
                    'url': reverse('dashboard:order_detail', kwargs={'order_number': o.order_number}),
                })

        # 2. Group Orders
        if has_capability(user, 'group_orders.view'):
            for g in GroupOrder.objects.filter(
                Q(title__icontains=q) | Q(invite_code__icontains=q)
            ).order_by('-created_at')[:limit]:
                results.append({
                    'type': 'group',
                    'type_label': 'دفعة جماعية',
                    'title': g.title,
                    'subtitle': f"رمز: {g.invite_code} · {g.slots.count()}/{g.planned_count}",
                    'url': reverse('dashboard:group_order_detail', kwargs={'group_id': g.id}),
                })

        # 3. Products (admin / catalog)
        if has_capability(user, 'catalog.view'):
            for p in Product.objects.filter(
                Q(name__icontains=q) | Q(slug__icontains=q)
            ).order_by('sort_order')[:limit]:
                results.append({
                    'type': 'product',
                    'type_label': 'منتج',
                    'title': p.name,
                    'subtitle': p.price_display,
                    'url': reverse('store:product_detail', kwargs={'slug': p.slug}),
                })

        # 4. Users (admin only)
        if has_capability(user, 'users.view'):
            for u in User.objects.filter(
                Q(username__icontains=q) | Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
            ).order_by('-date_joined')[:limit]:
                results.append({
                    'type': 'user',
                    'type_label': 'مستخدم',
                    'title': u.get_full_name() or u.username,
                    'subtitle': u.email or u.username,
                    'url': reverse('dashboard:users_list') + f'?q={u.username}',
                })

        return results[:15]

    @classmethod
    def get_notifications(cls, user) -> dict:
        items = []

        if has_capability(user, 'orders.verify_payment'):
            pending_orders = Order.objects.filter(status='payment_review').order_by('-payment_receipt_uploaded_at', '-created_at')[:5]
            for o in pending_orders:
                items.append({
                    'id': f"order-{o.order_number}",
                    'category': 'payment_review',
                    'title': f"إيصال بانتظار التدقيق — طلب #{o.order_number}",
                    'subtitle': f"{o.recipient_name} · {o.total_price:g} ر.س",
                    'url': reverse('dashboard:order_detail', kwargs={'order_number': o.order_number}),
                })

        if has_capability(user, 'reviews.moderate'):
            pending_reviews = ProductReview.objects.filter(is_approved=False).select_related('product').order_by('-created_at')[:5]
            for r in pending_reviews:
                items.append({
                    'id': f"review-{r.id}",
                    'category': 'review',
                    'title': f"تقييم بانتظار الاعتماد — {r.product.name}",
                    'subtitle': f"{r.author_name} ({r.rating}★)",
                    'url': reverse('dashboard:catalog') + '?tab=reviews',
                })

        if has_capability(user, 'orders.transition') and not has_capability(user, 'orders.verify_payment'):
            # Designer or production actionable queue
            target_status = 'designing' if user.is_authenticated else ''
            from .permissions import get_user_staff_role
            role = get_user_staff_role(user)
            if role == 'designer':
                target_status = 'designing'
                label = 'بانتظار التصميم'
            elif role == 'production':
                target_status = 'producing'
                label = 'قيد التنفيذ والتطريز'
            else:
                target_status = ''
                label = ''
            if target_status:
                for o in Order.objects.filter(status=target_status).order_by('-updated_at')[:5]:
                    items.append({
                        'id': f"task-{o.order_number}",
                        'category': 'workflow',
                        'title': f"طلب #{o.order_number} ({label})",
                        'subtitle': f"{o.recipient_name}",
                        'url': reverse('dashboard:order_detail', kwargs={'order_number': o.order_number}),
                    })

        return {
            'count': len(items),
            'items': items,
        }

    @classmethod
    def get_overview_analytics(cls, range_key: str = '30d') -> dict:
        now = timezone.now()
        orders_qs = Order.objects.all()
        if range_key == '7d':
            orders_qs = orders_qs.filter(created_at__gte=now - timedelta(days=7))
        elif range_key == '30d':
            orders_qs = orders_qs.filter(created_at__gte=now - timedelta(days=30))
        else:
            range_key = 'all'

        valid_orders = orders_qs.exclude(status__in=['cancelled', 'returned'])
        agg = valid_orders.aggregate(
            revenue=Sum('total_price'),
            count=Count('id'),
        )
        total_revenue = agg['revenue'] or Decimal('0.00')
        valid_count = agg['count'] or 0
        avg_order_value = (total_revenue / valid_count) if valid_count > 0 else Decimal('0.00')

        daily_rows = (
            valid_orders.annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(revenue=Sum('total_price'), count=Count('id'))
            .order_by('day')
        )
        chart_labels = [row['day'].strftime('%m/%d') for row in daily_rows if row['day']]
        chart_revenue = [float(row['revenue'] or 0) for row in daily_rows if row['day']]
        chart_counts = [int(row['count'] or 0) for row in daily_rows if row['day']]

        status_labels_map = dict(Order.STATUS_CHOICES)
        status_rows = (
            orders_qs.values('status')
            .annotate(count=Count('id'))
            .order_by('-count')
        )
        status_labels = [status_labels_map.get(r['status'], r['status']) for r in status_rows]
        status_counts = [int(r['count']) for r in status_rows]

        return {
            'range_key': range_key,
            'kpis': {
                'total_revenue': total_revenue,
                'total_orders': orders_qs.count(),
                'avg_order_value': avg_order_value,
                'pending_payment_review': Order.objects.filter(status='payment_review').count(),
                'active_groups': GroupOrder.objects.filter(status__in=['open', 'locked']).count(),
                'published_products': Product.objects.filter(is_published=True).count(),
            },
            'charts': {
                'daily_labels': chart_labels,
                'daily_revenue': chart_revenue,
                'daily_counts': chart_counts,
                'status_labels': status_labels,
                'status_counts': status_counts,
            },
            'recent_status_logs': OrderStatusHistory.objects.select_related('order', 'changed_by').order_by('-created_at')[:8],
            'recent_audit_logs': AdminAuditLog.objects.select_related('actor').order_by('-created_at')[:6],
        }

    @classmethod
    def filter_orders(cls, query: str = '', status: str = '', order_type: str = ''):
        qs = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')
        q = (query or '').strip()
        if q:
            q_filter = (
                Q(bank_sender_name__icontains=q)
                | Q(tracking_number__icontains=q)
                | Q(user__username__icontains=q)
                | Q(user__email__icontains=q)
                | Q(user__first_name__icontains=q)
            )
            if q.isdigit():
                q_filter |= Q(order_number=int(q))
            qs = qs.filter(q_filter)
        if status:
            qs = qs.filter(status=status)
        if order_type:
            qs = qs.filter(order_type=order_type)
        return qs
