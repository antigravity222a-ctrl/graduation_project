import json
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Order, OrderItem, Cart, CartItem, OrderStatusHistory

class OrderItemInline(admin.StackedInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('item_type', 'product', 'group_order', 'size', 'quantity', 'unit_price', 'total_price', 'formatted_custom_config')
    fields = ('item_type', 'product', 'group_order', 'size', 'quantity', 'unit_price', 'total_price', 'formatted_custom_config')

    def formatted_custom_config(self, instance):
        if not instance.custom_config:
            return "لا يوجد تخصيص (منتج قياسي)"
        formatted = json.dumps(instance.custom_config, ensure_ascii=False, indent=2)
        return format_html('<pre style="background: #2b1820; color: #f2e6dc; padding: 12px; border-radius: 8px; direction: ltr; font-size: 12px; max-height: 250px; overflow-y: auto;">{}</pre>', formatted)
    formatted_custom_config.short_description = 'تفاصيل التصميم المخصص (JSON Config)'


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('from_status', 'to_status', 'changed_by', 'notes', 'created_at')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'recipient_name', 'status_badge', 'order_type', 'total_price', 'receipt_thumbnail', 'created_at')
    list_filter = ('status', 'order_type', 'created_at')
    search_fields = ('order_number', 'user__username', 'bank_sender_name', 'tracking_number')
    readonly_fields = ('order_number', 'created_at', 'updated_at', 'receipt_preview', 'formatted_shipping_address')
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    
    fieldsets = (
        ('المعلومات الأساسية', {
            'fields': ('order_number', 'user', 'order_type', 'status', 'created_at')
        }),
        ('المبالغ والتكاليف', {
            'fields': ('subtotal', 'shipping_cost', 'discount_amount', 'total_price')
        }),
        ('إشعار التحويل البنكي والتحقق', {
            'fields': ('bank_sender_name', 'payment_receipt', 'receipt_preview', 'payment_receipt_uploaded_at')
        }),
        ('العنوان والشحن', {
            'fields': ('formatted_shipping_address', 'tracking_number', 'customer_notes')
        }),
    )

    actions = [
        'action_mark_payment_verified',
        'action_mark_designing',
        'action_mark_producing',
        'action_mark_prepared',
        'action_mark_shipped',
        'action_mark_completed',
    ]

    def status_badge(self, obj):
        colors = {
            'awaiting_payment': '#b45309', # amber
            'payment_review': '#1d4ed8',   # blue
            'reviewing': '#4338ca',        # indigo
            'designing': '#6d28d9',        # purple
            'awaiting_assignment': '#7c2d12',
            'producing': '#0f766e',        # teal
            'awaiting_revision': '#c2410c',
            'prepared': '#047857',         # emerald
            'awaiting_packaging': '#0284c7',
            'shipping_in_progress': '#0369a1',
            'awaiting_shipping': '#1e40af',
            'shipped': '#15803d',          # green
            'completed': '#166534',        # dark green
            'cancelled': '#b91c1c',        # red
            'returned': '#991b1b',
        }
        bg = colors.get(obj.status, '#374151')
        return format_html('<span style="background-color: {}; color: white; padding: 4px 10px; border-radius: 9999px; font-weight: bold; font-size: 11px;">{}</span>', bg, obj.get_status_display())
    status_badge.short_description = 'الحالة التشغيلية'

    def receipt_thumbnail(self, obj):
        if obj.payment_receipt:
            return format_html('<a href="{}" target="_blank"><img src="{}" style="width: 45px; height: 45px; object-fit: cover; border-radius: 6px; border: 1px solid #ccc;"/></a>', obj.payment_receipt.url, obj.payment_receipt.url)
        return format_html('<span style="color: #9ca3af;">لا يوجد إيصال</span>')
    receipt_thumbnail.short_description = 'إيصال التحويل'

    def receipt_preview(self, obj):
        if obj.payment_receipt:
            return format_html('<div><a href="{}" target="_blank"><img src="{}" style="max-width: 380px; max-height: 400px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);"/></a><p style="margin-top: 6px; color: #555;">(انقري لفتح الإشعار بالحجم الكامل)</p></div>', obj.payment_receipt.url, obj.payment_receipt.url)
        return "لم يتم رفع إشعار بعد."
    receipt_preview.short_description = 'معاينة صورة الإيصال البنكي'

    def formatted_shipping_address(self, obj):
        addr = obj.shipping_address or {}
        return format_html(
            "<strong>الاسم:</strong> {}<br>"
            "<strong>الجوال:</strong> {}<br>"
            "<strong>المدينة/الحي:</strong> {} - {}<br>"
            "<strong>الشارع:</strong> {}<br>"
            "<strong>العنوان الوطني:</strong> {}",
            addr.get('full_name', '-'),
            addr.get('phone', '-'),
            addr.get('city', '-'),
            addr.get('district', '-'),
            addr.get('street', '-'),
            addr.get('national_address', '-')
        )
    formatted_shipping_address.short_description = 'تفاصيل العنوان الوطني'

    # إجراءات الإدارة السريعة بضغطة زر
    @admin.action(description='تأكيد الدفع البنكي وتحويل الحالة إلى (بانتظار المراجعة)')
    def action_mark_payment_verified(self, request, queryset):
        for o in queryset:
            o.status = 'reviewing'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status='payment_review', to_status='reviewing', changed_by=request.user, notes='تم اعتماد إشعار التحويل البنكي بواسطة المشرف.')
        self.message_user(request, f'تم اعتماد وتأكيد إشعار الدفع لـ {queryset.count()} طلب.')

    @admin.action(description='تحويل الطلبات المحددة إلى (قيد التصميم والباترون)')
    def action_mark_designing(self, request, queryset):
        for o in queryset:
            old = o.status
            o.status = 'designing'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status=old, to_status='designing', changed_by=request.user, notes='تم البدء بإعداد ملفات التصميم والتطريز.')
        self.message_user(request, 'تم تحويل الطلبات إلى قيد التصميم.')

    @admin.action(description='تحويل الطلبات المحددة إلى (قيد التنفيذ والتطريز)')
    def action_mark_producing(self, request, queryset):
        for o in queryset:
            old = o.status
            o.status = 'producing'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status=old, to_status='producing', changed_by=request.user, notes='الطلب الآن في خط الإنتاج والتطريز الفعلي.')
        self.message_user(request, 'تم تحويل الطلبات إلى قيد الإنتاج والتطريز.')

    @admin.action(description='تحويل الطلبات المحددة إلى (تم التجهيز)')
    def action_mark_prepared(self, request, queryset):
        for o in queryset:
            old = o.status
            o.status = 'prepared'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status=old, to_status='prepared', changed_by=request.user, notes='اكتمل تطريز وخياطة القطع.')
        self.message_user(request, 'تم تحديث الحالة إلى تم التجهيز.')

    @admin.action(description='تحويل الطلبات المحددة إلى (تم الشحن)')
    def action_mark_shipped(self, request, queryset):
        for o in queryset:
            old = o.status
            o.status = 'shipped'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status=old, to_status='shipped', changed_by=request.user, notes='تم تسليم الشحنة لشركة النقل وإصدار البوليصة.')
        self.message_user(request, 'تم تحويل الطلبات إلى تم الشحن.')

    @admin.action(description='تحويل الطلبات المحددة إلى (تم التسليم بنجاح)')
    def action_mark_completed(self, request, queryset):
        for o in queryset:
            old = o.status
            o.status = 'completed'
            o.save()
            OrderStatusHistory.objects.create(order=o, from_status=old, to_status='completed', changed_by=request.user, notes='استلم العميل الطلب بنجاح.')
        self.message_user(request, 'تم إكمال الطلبات بنجاح.')

