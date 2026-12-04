from django.db.models import Q
from django.urls import reverse
from apps.orders.models import Order
from apps.store.models import Product, ProductReview
from apps.group_orders.models import GroupOrder
from apps.accounts.models import User
from .permissions import has_capability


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
                    'url': reverse('orders:order_detail', kwargs={'order_number': o.order_number}),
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
                    'url': reverse('dashboard:overview'),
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
                    'url': reverse('dashboard:overview'),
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
                    'url': reverse('orders:order_detail', kwargs={'order_number': o.order_number}),
                })

        if has_capability(user, 'reviews.moderate'):
            pending_reviews = ProductReview.objects.filter(is_approved=False).select_related('product').order_by('-created_at')[:5]
            for r in pending_reviews:
                items.append({
                    'id': f"review-{r.id}",
                    'category': 'review',
                    'title': f"تقييم بانتظار الاعتماد — {r.product.name}",
                    'subtitle': f"{r.author_name} ({r.rating}★)",
                    'url': reverse('store:product_detail', kwargs={'slug': r.product.slug}),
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
                        'url': reverse('orders:order_detail', kwargs={'order_number': o.order_number}),
                    })

        return {
            'count': len(items),
            'items': items,
        }
