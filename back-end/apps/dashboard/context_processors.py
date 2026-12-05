from .permissions import get_user_staff_role


def dashboard_access_processor(request):
    """Expose whether the current user has staff/admin access to the dashboard."""
    user = getattr(request, 'user', None)
    staff_role = get_user_staff_role(user) if user else None
    return {
        'has_dashboard_access': bool(staff_role),
        'staff_role': staff_role,
    }
