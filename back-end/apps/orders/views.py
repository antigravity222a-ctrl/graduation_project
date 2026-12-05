import json
import os
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse, FileResponse, HttpResponseForbidden, Http404
from django.conf import settings

from .models import Order, OrderItem, Cart, CartItem, Coupon
from .services import OrderService
from apps.store.models import Product, SiteSetting
from apps.accounts.models import NationalAddress


def get_bank_transfer_info() -> dict:
    base = dict(getattr(settings, 'BANK_TRANSFER_INFO', {}))
    key_map = {
        'bank_name': 'bank_name',
        'bank_account_name': 'account_name',
        'bank_iban': 'iban',
        'bank_account_number': 'account_number',
    }
    for row in SiteSetting.objects.filter(key__in=key_map.keys()):
        if row.value.strip():
            base[key_map[row.key]] = row.value.strip()
    return base

ALLOWED_RECEIPT_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.pdf'}
MAX_RECEIPT_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def _is_active_staff(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    staff = getattr(user, 'staff_account', None)
    return bool(staff and staff.active and staff.deleted_at is None)


def _user_can_access_order(request, order: Order) -> bool:
    if _is_active_staff(request.user):
        return True
    if order.user is not None:
        return request.user.is_authenticated and order.user == request.user
    guest_orders = request.session.get('guest_order_numbers', [])
    return order.order_number in guest_orders

def cart_view(request):
    """عرض سلة التسوق وتفاصيل التكلفة"""
    cart = OrderService.get_or_create_cart(request)
    return render(request, 'orders/cart.html', {'cart': cart})


@require_http_methods(["POST"])
def add_product_to_cart_view(request):
    """إضافة منتج جاهز إلى السلة"""
    product_id = request.POST.get('product_id')
    product = get_object_or_404(Product, id=product_id, is_published=True)

    try:
        quantity = max(1, min(100, int(request.POST.get('quantity', 1))))
    except (TypeError, ValueError):
        quantity = 1
    size = request.POST.get('size', '')
    notes = request.POST.get('notes', '')
    
    # حقول إضافية كالتطريز المخصص
    selections = {}
    for key in ['embroidery_name', 'graduation_year', 'sash_color', 'cap_size']:
        if key in request.POST:
            selections[key] = request.POST[key]
            
    cart = OrderService.get_or_create_cart(request)
    OrderService.add_ready_made_product(
        cart=cart,
        product=product,
        quantity=quantity,
        size=size,
        notes=notes,
        selections=selections
    )
    messages.success(request, f'تمت إضافة "{product.name}" إلى سلة المشتريات!')
    return redirect('orders:cart')


@require_http_methods(["POST"])
def add_custom_jacket_to_cart_view(request):
    """إضافة جاكيت مخصص من مصمم الجاكيتات إلى السلة عبر AJAX"""
    try:
        data = json.loads(request.body)
        config = data.get('config', {})
        quantity = int(data.get('quantity', 1))
        size = data.get('size', config.get('finishing', {}).get('size', 'M'))
        
        cart = OrderService.get_or_create_cart(request)
        item = OrderService.add_custom_jacket(
            cart=cart,
            config=config,
            size=size,
            quantity=quantity
        )
        return JsonResponse({
            'success': True,
            'item_id': item.id,
            'cart_count': cart.total_count,
            'message': 'تمت إضافة تصميم الجاكيت إلى سلة المشتريات!'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_http_methods(["POST"])
def apply_coupon_view(request):
    """تطبيق أو إزالة كود خصم على سلة المشتريات"""
    cart = OrderService.get_or_create_cart(request)
    if request.POST.get('remove') == '1':
        cart.applied_coupon = None
        cart.save(update_fields=['applied_coupon'])
        messages.info(request, 'تمت إزالة كود الخصم.')
        return redirect('orders:cart')

    code = request.POST.get('coupon_code', '').strip().upper()
    if not code:
        messages.error(request, 'يرجى إدخال كود الخصم.')
        return redirect('orders:cart')

    coupon = Coupon.objects.filter(code=code).first()
    if not coupon:
        messages.error(request, 'كود الخصم غير موجود.')
        return redirect('orders:cart')

    ok, err_msg = coupon.is_valid_for_subtotal(cart.subtotal)
    if not ok:
        messages.error(request, err_msg)
        return redirect('orders:cart')

    cart.applied_coupon = coupon
    cart.save(update_fields=['applied_coupon'])
    messages.success(request, f'تم تطبيق كود الخصم "{coupon.code}" بنجاح!')
    return redirect('orders:cart')


@require_http_methods(["POST"])
def remove_cart_item_view(request, item_id):
    """حذف عنصر من السلة"""
    cart = OrderService.get_or_create_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()
    messages.info(request, 'تمت إزالة العنصر من السلة.')
    return redirect('orders:cart')


def checkout_view(request):
    """صفحة إتمام الطلب وتحديد عنوان التوصيل"""
    cart = OrderService.get_or_create_cart(request)
    if not cart.items.exists():
        messages.warning(request, 'سلة المشتريات فارغة.')
        return redirect('store:shop')

    addresses = request.user.addresses.all() if request.user.is_authenticated else []
    
    if request.method == 'POST':
        # التحقق من العنوان الوطني
        address_id = request.POST.get('address_id')
        if address_id and request.user.is_authenticated:
            saved_addr = get_object_or_404(NationalAddress, id=address_id, user=request.user)
            shipping_address = {
                'full_name': saved_addr.full_name,
                'phone': saved_addr.phone,
                'city': saved_addr.city,
                'district': saved_addr.district,
                'street': saved_addr.street,
                'national_address': saved_addr.national_address,
                'details': saved_addr.details,
            }
        else:
            shipping_address = {
                'full_name': request.POST.get('full_name', '').strip(),
                'phone': request.POST.get('phone', '').strip(),
                'city': request.POST.get('city', '').strip(),
                'district': request.POST.get('district', '').strip(),
                'street': request.POST.get('street', '').strip(),
                'national_address': request.POST.get('national_address', '').strip(),
                'details': request.POST.get('details', '').strip(),
            }
            if not shipping_address['full_name'] or not shipping_address['phone'] or not shipping_address['city']:
                messages.error(request, 'يرجى استكمال الحقول الإلزامية لعنوان التوصيل.')
                return render(request, 'orders/checkout.html', {'cart': cart, 'addresses': addresses})

        notes = request.POST.get('notes', '')
        
        try:
            order = OrderService.convert_cart_to_order(
                cart=cart,
                shipping_address=shipping_address,
                customer_notes=notes,
                user=request.user if request.user.is_authenticated else None
            )
            if order.user is None:
                guest_orders = list(request.session.get('guest_order_numbers', []))
                if order.order_number not in guest_orders:
                    guest_orders.append(order.order_number)
                request.session['guest_order_numbers'] = guest_orders
                request.session.modified = True
            messages.success(request, f'تم تثبيت طلبكِ بنجاح برقم #{order.order_number}! يرجى تحويل المبلغ ورفع الإيصال.')
            return redirect('orders:payment_receipt', order_number=order.order_number)
        except Exception as e:
            messages.error(request, str(e))

    return render(request, 'orders/checkout.html', {
        'cart': cart,
        'addresses': addresses,
        'bank_info': get_bank_transfer_info(),
    })


def payment_receipt_view(request, order_number):
    """صفحة استعراض بيانات مصرف الراجحي ورفع صورة إشعار التحويل البنكي"""
    order = get_object_or_404(Order, order_number=order_number)
    if not _user_can_access_order(request, order):
        return HttpResponseForbidden('لا تملكين صلاحية الوصول إلى هذا الطلب.')

    if request.method == 'POST':
        sender_name = request.POST.get('sender_name', '').strip()
        receipt_file = request.FILES.get('receipt_file')

        if not sender_name:
            messages.error(request, 'يرجى إدخال اسم صاحب الحساب البنكي المحوّل منه.')
        elif not receipt_file:
            messages.error(request, 'يرجى إرفاق صورة إشعار أو إيصال التحويل البنكي.')
        else:
            ext = os.path.splitext(receipt_file.name or '')[1].lower()
            if ext not in ALLOWED_RECEIPT_EXTENSIONS:
                messages.error(request, 'صيغة الملف غير مدعومة. يرجى رفع صورة (JPG/PNG/WEBP) أو ملف PDF.')
            elif receipt_file.size > MAX_RECEIPT_SIZE_BYTES:
                messages.error(request, 'حجم الملف يتجاوز الحد المسموح (10MB).')
            else:
                OrderService.submit_payment_receipt(order, sender_name, receipt_file)
                messages.success(request, 'تم رفع إشعار التحويل البنكي بنجاح! طلبكِ الآن قيد المراجعة والتدقيق من الإدارة.')
                return redirect('orders:order_detail', order_number=order.order_number)

    return render(request, 'orders/payment_receipt.html', {
        'order': order,
        'bank_info': get_bank_transfer_info(),
    })


def order_detail_view(request, order_number):
    """صفحة متابعة تفاصيل الطلب وآلة الحالات الـ 15"""
    order = get_object_or_404(Order, order_number=order_number)

    if not _user_can_access_order(request, order):
        return HttpResponseForbidden('لا تملكين صلاحية الاطلاع على هذا الطلب.')

    history = order.history_logs.all()
    return render(request, 'orders/order_detail.html', {
        'order': order,
        'history': history,
        'items': order.items.all(),
        'bank_info': get_bank_transfer_info(),
    })


def order_receipt_file_view(request, order_number):
    """خدمة ملف إيصال الدفع بشكل محمي للمالك أو الموظف المصرح فقط"""
    order = get_object_or_404(Order, order_number=order_number)
    if not _user_can_access_order(request, order):
        return HttpResponseForbidden('غير مصرح بالوصول إلى ملف الإيصال.')
    if not order.payment_receipt:
        raise Http404('لا يوجد إيصال مرفق لهذا الطلب.')
    return FileResponse(order.payment_receipt.open('rb'), as_attachment=False)


@login_required
def user_orders_list_view(request):
    """سجل جميع طلبات العميل الحالي"""
    orders = request.user.orders.all().order_by('-created_at')
    return render(request, 'accounts/orders_list.html', {'orders': orders})

