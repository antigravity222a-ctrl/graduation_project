import random
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from apps.store.models import Product
from apps.group_orders.models import GroupOrder

def generate_order_number():
    return random.randint(100000, 999999)

class Order(models.Model):
    # الحالات التشغيلية الـ 16 للنظام
    STATUS_CHOICES = [
        ('awaiting_payment', 'في انتظار الدفع (Awaiting Payment)'),
        ('payment_review', 'مراجعة إشعار الدفع البنكي (Payment Review)'),
        ('reviewing', 'بانتظار المراجعة والتدقيق (Reviewing)'),
        ('designing', 'قيد إعداد التصميم والباترون (Designing)'),
        ('awaiting_assignment', 'بانتظار الإسناد لورشة التنفيذ (Awaiting Assignment)'),
        ('producing', 'قيد التنفيذ والتطريز (In Production)'),
        ('awaiting_revision', 'بانتظار التعديل من العميل (Awaiting Revision)'),
        ('prepared', 'تم التجهيز والانتهاء من التطريز (Prepared)'),
        ('awaiting_packaging', 'بانتظار التغليف الفاخر (Awaiting Packaging)'),
        ('shipping_in_progress', 'قيد التجهيز للشحن (Shipping in Progress)'),
        ('awaiting_shipping', 'تم تسليم الشحنة لشركة النقل (Awaiting Shipping)'),
        ('shipped', 'تم الشحن مع رقم التتبع (Shipped)'),
        ('completed', 'تم التسليم بنجاح (Completed)'),
        ('cancelled', 'طلب ملغي (Cancelled)'),
        ('returned', 'طلب مسترجع (Returned)'),
    ]

    ORDER_TYPE_CHOICES = [
        ('individual', 'طلب فردي مخصص'),
        ('group', 'طلب دفعة تخرج جماعية'),
        ('ready_made', 'منتجات جاهزة من المتجر'),
        ('mixed', 'طلب مجمع ومتنوع'),
    ]

    order_number = models.PositiveBigIntegerField(unique=True, default=generate_order_number, verbose_name='رقم الطلب')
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
        return f"طلب #{self.order_number} ({self.get_status_display()}) - {self.total_price:g} ر.س"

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


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='carts')
    session_key = models.CharField(max_length=40, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum(item.total_price for item in self.items.all())

    @property
    def shipping(self):
        return Decimal('30.00') if self.total_count > 0 else Decimal('0.00')

    @property
    def grand_total(self):
        return self.subtotal + self.shipping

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

