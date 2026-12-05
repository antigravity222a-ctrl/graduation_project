from decimal import Decimal
from django.db.models import F
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Order, OrderItem, Cart, CartItem, OrderStatusHistory
from apps.store.models import Product
from apps.customizer.services import PricingEngine

class OrderService:
    """
    خدمات إدارة السلة والطلبات ومعالجة الدفع البنكي
    """

    @classmethod
    def get_or_create_cart(cls, request) -> Cart:
        """جلب أو إنشاء سلة التسوق للمستخدم الحالي أو الزائر"""
        if not request.session.session_key:
            request.session.save()
        session_key = request.session.session_key

        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).first()
            if not cart:
                # دمج سلة الجلسة غير المسجلة مع حساب العميل
                cart = Cart.objects.filter(session_key=session_key).first()
                if cart:
                    cart.user = request.user
                    cart.save()
                else:
                    cart = Cart.objects.create(user=request.user, session_key=session_key)
            return cart
        else:
            cart, _ = Cart.objects.get_or_create(session_key=session_key)
            return cart

    @classmethod
    def add_custom_jacket(cls, cart: Cart, config: dict, size: str = 'M', quantity: int = 1) -> CartItem:
        """إضافة جاكيت مخصص من مصمم الجاكيتات إلى السلة بعد إعادة التحقق من السعر"""
        qty = max(1, int(quantity))
        calc = PricingEngine.calculate_single_jacket(config=config, quantity=qty)
        unit_price = calc['final_single_price']
        total_price = unit_price * Decimal(qty)

        name_on_back = config.get('back', {}).get('name', {}).get('text', '')
        selections = {
            'name_on_back': name_on_back,
            'materials': config.get('materials', {}),
            'colors': config.get('colors', {}),
            'addons': calc['addons'],
        }

        item = CartItem.objects.create(
            cart=cart,
            item_type='custom_jacket',
            custom_config=config,
            size=size or config.get('finishing', {}).get('size', 'M'),
            quantity=qty,
            unit_price=unit_price,
            total_price=total_price,
            selections=selections
        )
        return item

    @classmethod
    def add_ready_made_product(cls, cart: Cart, product: Product, quantity: int = 1, size: str = '', notes: str = '', selections: dict = None) -> CartItem:
        """إضافة منتج جاهز من المتجر (طقم، عباية، قبعة، بروش)"""
        qty = max(1, int(quantity))
        unit_price = product.base_price if product.base_price > 0 else Decimal('150.00')
        total_price = unit_price * Decimal(qty)

        item_selections = selections or {}
        if notes:
            item_selections['notes'] = notes
        if size:
            item_selections['size'] = size

        item = CartItem.objects.create(
            cart=cart,
            item_type='ready_made',
            product=product,
            size=size,
            quantity=qty,
            unit_price=unit_price,
            total_price=total_price,
            selections=item_selections
        )
        return item

    @classmethod
    def convert_cart_to_order(cls, cart: Cart, shipping_address: dict, customer_notes: str = '', user=None) -> Order:
        """تثبيت السلة وتحويلها إلى طلب نهائي بانتظار الدفع (awaiting_payment)"""
        items = cart.items.all()
        if not items.exists():
            raise ValidationError("سلة المشتريات فارغة.")

        subtotal = cart.subtotal
        discount_amount = cart.discount_amount
        shipping_cost = cart.shipping
        grand_total = cart.grand_total
        applied_coupon = cart.applied_coupon

        # تحديد نوع الطلب العام
        types = set(items.values_list('item_type', flat=True))
        if 'group_order' in types:
            order_type = 'group'
        elif 'custom_jacket' in types and len(types) == 1:
            order_type = 'individual'
        elif 'ready_made' in types and len(types) == 1:
            order_type = 'ready_made'
        else:
            order_type = 'mixed'

        order = Order.objects.create(
            user=user if (user and user.is_authenticated) else None,
            order_type=order_type,
            status='awaiting_payment',
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            discount_amount=discount_amount,
            total_price=grand_total,
            shipping_address=shipping_address,
            customer_notes=customer_notes
        )
        if applied_coupon and discount_amount > 0:
            applied_coupon.__class__.objects.filter(id=applied_coupon.id).update(used_count=F('used_count') + 1)
            cart.applied_coupon = None
            cart.save(update_fields=['applied_coupon'])

        # نقل كافة عناصر السلة إلى OrderItem
        for ci in items:
            OrderItem.objects.create(
                order=order,
                item_type=ci.item_type,
                product=ci.product,
                group_order=ci.group_order,
                custom_config=ci.custom_config,
                selections=ci.selections,
                size=ci.size,
                quantity=ci.quantity,
                unit_price=ci.unit_price,
                total_price=ci.total_price
            )

        # إفراغ السلة بعد التثبيت
        items.delete()

        # تسجيل أول حالة في سجل التدقيق
        OrderStatusHistory.objects.create(
            order=order,
            from_status='',
            to_status='awaiting_payment',
            changed_by=user if (user and user.is_authenticated) else None,
            notes='تم تثبيت الطلب بنجاح، بانتظار إشعار التحويل البنكي.'
        )

        return order

    @classmethod
    def submit_payment_receipt(cls, order: Order, sender_name: str, receipt_file) -> Order:
        """رفع إشعار الحوالة البنكية وتحديث الحالة إلى payment_review"""
        order.bank_sender_name = sender_name.strip()
        order.payment_receipt = receipt_file
        order.payment_receipt_uploaded_at = timezone.now()
        
        old_status = order.status
        order.status = 'payment_review'
        order.save()

        OrderStatusHistory.objects.create(
            order=order,
            from_status=old_status,
            to_status='payment_review',
            notes=f'قام العميل برفع إيصال التحويل البنكي باسم: {sender_name}'
        )
        return order

    @classmethod
    def transition_status(cls, order: Order, new_status: str, user=None, notes: str = '') -> Order:
        """تحديث الحالة التشغيلية للطلب وتسجيلها في سجل التاريخ"""
        old_status = order.status
        order.status = new_status
        order.save()

        OrderStatusHistory.objects.create(
            order=order,
            from_status=old_status,
            to_status=new_status,
            changed_by=user,
            notes=notes or f'تغيير الحالة إلى {order.get_status_display()}'
        )
        return order

