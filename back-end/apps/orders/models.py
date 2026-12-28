import random
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from apps.store.models import Product, SiteSetting
from apps.group_orders.models import GroupOrder
from apps.customizer.models import PricingConfig
from apps.dashboard.image_utils import convert_field_to_webp

def generate_order_number():
    year = timezone.now().year
    prefix = f"YA{year}"
    last_num = (
        Order.objects.filter(order_number__startswith=prefix)
        .order_by('-order_number')
        .values_list('order_number', flat=True)
        .first()
    )
    seq = 1
    if last_num:
        tail = str(last_num)[len(prefix):]
        if tail.isdigit():
            seq = int(tail) + 1
    candidate = f"{prefix}{seq:04d}"
    while Order.objects.filter(order_number=candidate).exists():
        seq += 1
        candidate = f"{prefix}{seq:04d}"
    return candidate

class Order(models.Model):
    # الحالات التشغيلية الـ 16 للنظام
    STATUS_CHOICES = [
        ('awaiting_payment', 'في انتظار الدفع'),
        ('payment_review', 'مراجعة إشعار الدفع البنكي'),
        ('reviewing', 'بانتظار المراجعة والتدقيق'),
        ('designing', 'قيد إعداد التصميم والباترون'),
        ('awaiting_assignment', 'بانتظار الإسناد لورشة التنفيذ'),
        ('producing', 'قيد التنفيذ والتطريز'),
        ('awaiting_revision', 'بانتظار التعديل من العميل'),
        ('prepared', 'تم التجهيز والانتهاء من التطريز'),
        ('awaiting_packaging', 'بانتظار التغليف الفاخر'),
        ('shipping_in_progress', 'قيد التجهيز للشحن'),
        ('awaiting_shipping', 'تم تسليم الشحنة لشركة النقل'),
        ('shipped', 'تم الشحن'),
        ('completed', 'تم التسليم بنجاح'),
        ('cancelled', 'طلب ملغي'),
        ('returned', 'طلب مسترجع'),
    ]

    ORDER_TYPE_CHOICES = [
        ('individual', 'طلب فردي مخصص'),
        ('group', 'طلب دفعة تخرج جماعية'),
        ('ready_made', 'منتجات جاهزة من المتجر'),
        ('mixed', 'طلب مجمع ومتنوع'),
    ]

    order_number = models.CharField(max_length=32, unique=True, default=generate_order_number, verbose_name='رقم الطلب')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders', verbose_name='العميل')
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE_CHOICES, default='individual', verbose_name='نوع الطلب')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='awaiting_payment', verbose_name='حالة الطلب التشغيلية')

    # المبالغ المالية
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='المجموع الفرعي')
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('30.00'), verbose_name='رسوم الشحن والتوصيل')
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='مبلغ الخصم')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='المبلغ الإجمالي المستحق (ر.س)')

    # تفاصيل العنوان والمستلم
    shipping_address = models.JSONField(default=dict, verbose_name='بيانات العنوان الوطني للتوصيل')
    customer_notes = models.TextField(blank=True, verbose_name='ملاحظات العميل للتنفيذ والتوصيل')

    # بيانات الدفع بالتحويل البنكي
    payment_method = models.CharField(max_length=30, default='bank_transfer', verbose_name='طريقة الدفع')
    bank_sender_name = models.CharField(max_length=150, blank=True, verbose_name='اسم صاحب الحساب المحوّل منه')
    payment_receipt = models.FileField(upload_to='receipts/%Y/%m/', blank=True, null=True, verbose_name='صورة إشعار الحوالة البنكية')
    payment_receipt_uploaded_at = models.DateTimeField(null=True, blank=True, verbose_name='وقت رفع الإيصال')

    tracking_number = models.CharField(max_length=100, blank=True, verbose_name='رقم بوليصة الشحن والتتبع')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ إنشاء الطلب')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ آخر تحديث')

    class Meta:
        verbose_name = 'الطلب'
        verbose_name_plural = 'سجل جميع الطلبات (Orders)'
        ordering = ['-created_at']

    def __str__(self):
        return f"طلب #{self.order_number} ({self.get_status_display()}) - {self.total_price:g} ريال"

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.payment_receipt, max_dim=1800, quality=85, default_stem='receipt')
        super().save(*args, **kwargs)

    @property
    def recipient_name(self):
        return self.shipping_address.get('full_name') or (self.user.get_full_name() if self.user else 'عميل')


class OrderItem(models.Model):
    ITEM_TYPE_CHOICES = [
        ('ready_made', 'منتج جاهز قياسي'),
        ('custom_jacket', 'جاكيت مخصص فردي'),
        ('group_order', 'دفعة تخرج جماعية مجمعة'),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='الطلب')
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES, default='custom_jacket', verbose_name='نوع العنصر')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='المنتج المرتبط')
    group_order = models.ForeignKey(GroupOrder, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='الطلب الجماعي')
    
    # تكوين التصميم المخصص
    custom_config = models.JSONField(blank=True, default=dict, verbose_name='بيانات التخصيص الكاملة (JSON State)')
    selections = models.JSONField(blank=True, default=dict, verbose_name='الخيارات الإضافية والتطريز')
    size = models.CharField(max_length=20, blank=True, verbose_name='المقاس')
    
    quantity = models.PositiveIntegerField(default=1, verbose_name='الكمية')
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='سعر الحبة (ر.س)')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='الإجمالي (ر.س)')

    class Meta:
        verbose_name = 'عنصر في الطلب'
        verbose_name_plural = 'عناصر وتفاصيل الطلب'

    def __str__(self):
        if self.item_type == 'custom_jacket':
            name_text = self.custom_config.get('back', {}).get('name', {}).get('text', '')
            return f"جاكيت سينيور مخصص ({name_text}) - {self.size}"
        elif self.item_type == 'group_order':
            return f"دفعة تخرج: {self.group_order.title if self.group_order else 'جماعي'} ({self.quantity} جاكيت)"
        return f"{self.product.name if self.product else 'منتج'} ({self.quantity})"


class Coupon(models.Model):
    DISCOUNT_TYPES = [
        ('percent', 'نسبة مئوية (%)'),
        ('fixed', 'مبلغ ثابت (ر.س)'),
    ]
    code = models.CharField(max_length=40, unique=True, verbose_name='كود الخصم')
    discount_type = models.CharField(max_length=15, choices=DISCOUNT_TYPES, default='percent', verbose_name='نوع الخصم')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='قيمة الخصم')
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name='الحد الأدنى للطلب')
    max_uses = models.PositiveIntegerField(default=0, verbose_name='الحد الأقصى للاستخدام (0 = غير محدود)')
    used_count = models.PositiveIntegerField(default=0, verbose_name='عدد مرات الاستخدام')
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ الانتهاء')
    is_active = models.BooleanField(default=True, verbose_name='مفعل')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'كوبون خصم'
        verbose_name_plural = 'كوبونات الخصم والعروض'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} ({self.discount_value})"

    def save(self, *args, **kwargs):
        self.code = (self.code or '').strip().upper()
        super().save(*args, **kwargs)

    def is_valid_for_subtotal(self, subtotal: Decimal) -> tuple[bool, str]:
        if not self.is_active:
            return False, 'كود الخصم غير مفعل حالياً.'
        if self.expires_at and timezone.now() > self.expires_at:
            return False, 'انتهت صلاحية كود الخصم.'
        if self.max_uses > 0 and self.used_count >= self.max_uses:
            return False, 'تم استنفاد الحد الأقصى لاستخدام هذا الكود.'
        if subtotal < self.min_order_amount:
            return False, f'الحد الأدنى لتطبيق الكود هو {self.min_order_amount:g} ر.س.'
        return True, ''

    def compute_discount(self, subtotal: Decimal) -> Decimal:
        ok, _ = self.is_valid_for_subtotal(subtotal)
        if not ok or subtotal <= 0:
            return Decimal('0.00')
        if self.discount_type == 'percent':
            disc = (subtotal * self.discount_value) / Decimal('100.00')
        else:
            disc = self.discount_value
        return min(subtotal, max(Decimal('0.00'), disc.quantize(Decimal('0.01'))))


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='carts')
    session_key = models.CharField(max_length=40, blank=True, null=True)
    applied_coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, related_name='carts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum((item.total_price for item in self.items.all()), Decimal('0.00'))

    @property
    def discount_amount(self):
        if not self.applied_coupon:
            return Decimal('0.00')
        return self.applied_coupon.compute_discount(self.subtotal)

    @property
    def shipping(self):
        if self.total_count <= 0:
            return Decimal('0.00')
        threshold_row = SiteSetting.objects.filter(key='free_shipping_threshold').first()
        if threshold_row:
            try:
                threshold = Decimal(threshold_row.value)
                if threshold > 0 and self.subtotal >= threshold:
                    return Decimal('0.00')
            except Exception:
                pass
        shipping_cfg = PricingConfig.objects.filter(key='shipping_local').first()
        return shipping_cfg.value if shipping_cfg else Decimal('30.00')

    @property
    def grand_total(self):
        net_sub = max(Decimal('0.00'), self.subtotal - self.discount_amount)
        return net_sub + self.shipping

    @property
    def total(self):
        return self.grand_total


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(max_length=20, default='ready_made')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    group_order = models.ForeignKey(GroupOrder, on_delete=models.SET_NULL, null=True, blank=True)
    custom_config = models.JSONField(blank=True, default=dict)
    selections = models.JSONField(blank=True, default=dict)
    size = models.CharField(max_length=20, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='history_logs', verbose_name='الطلب')
    from_status = models.CharField(max_length=30, verbose_name='الحالة السابقة')
    to_status = models.CharField(max_length=30, verbose_name='الحالة الجديدة')
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='الموظف / العميل')
    notes = models.TextField(blank=True, verbose_name='ملاحظات التغيير')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='توقيت الانتقال')

    class Meta:
        verbose_name = 'سجل تدقيق حالة الطلب'
        verbose_name_plural = 'سجلات تدقيق حالات الطلبات'
        ordering = ['-created_at']

