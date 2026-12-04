import random
import string
from django.db import models
from django.contrib.auth.models import User

def generate_invite_code():
    chars = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choices(chars, k=5))
    return f"SEC26-{suffix}"

class GroupOrder(models.Model):
    STATUS_CHOICES = [
        ('open', 'مفتوح لاستقبال انضمام ومقاسات الطلاب'),
        ('locked', 'مقفل للمراجعة النهائية من قائد الدفعة'),
        ('converted', 'تم التحويل إلى سلة الشراء واعتماد الطلب'),
        ('cancelled', 'ملغي'),
    ]

    leader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='led_group_orders', verbose_name='قائد الدفعة')
    title = models.CharField(max_length=150, verbose_name='اسم الدفعة / المجموعة')
    invite_code = models.CharField(max_length=20, unique=True, default=generate_invite_code, verbose_name='رمز الانضمام (Invite Code)')
    planned_count = models.PositiveIntegerField(default=15, verbose_name='العدد المستهدف للدفعة')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open', verbose_name='حالة المجموعة')
    shared_config = models.JSONField(verbose_name='التصميم الموحد للدفعة (الخامات، الألوان، وشعار الظهر الموحد)')
    allow_member_custom_shared = models.BooleanField(default=False, verbose_name='السماح للطلاب بتعديل التصميم المشترك (+20 ر.س)')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'طلب دفعة تخرج جماعية'
        verbose_name_plural = 'طلبات دفعات التخرج الجماعية (Group Orders)'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} [{self.invite_code}] - {self.slots.count()}/{self.planned_count}"

    @property
    def confirmed_slots_count(self):
        return self.slots.filter(is_confirmed=True).count()

    @property
    def is_locked(self):
        return self.status in ['locked', 'converted', 'cancelled']


class GroupOrderSlot(models.Model):
    SIZE_CHOICES = [
        ('XS', 'XS (24" / 20.5")'),
        ('S', 'S (24.4" / 21.5")'),
        ('M', 'M (24.8" / 22.5")'),
        ('L', 'L (25.6" / 23.4")'),
        ('XL', 'XL (26.4" / 24.4")'),
        ('2XL', '2XL (27.2" / 25.4")'),
        ('3XL', '3XL (28" / 26.4")'),
        ('4XL', '4XL (28.7" / 27.4")'),
    ]

    group = models.ForeignKey(GroupOrder, on_delete=models.CASCADE, related_name='slots', verbose_name='مجموعة التخرج')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='group_slots', verbose_name='عضو الدفعة')
    student_name = models.CharField(max_length=100, verbose_name='اسم الطالب / الطالبة')
    student_phone = models.CharField(max_length=20, blank=True, verbose_name='رقم الجوال')
    size = models.CharField(max_length=10, choices=SIZE_CHOICES, default='M', verbose_name='المقاس المختار')
    position = models.PositiveIntegerField(default=1, verbose_name='رقم المقعد')
    is_leader = models.BooleanField(default=False, verbose_name='مقعد القائد')
    is_confirmed = models.BooleanField(default=False, verbose_name='تم تأكيد المقاس والاسم')
    
    # تفاصيل التخصيص الفردي للطالب (الاسم على الظهر، باتشات الأكمام الخاصة)
    slot_config = models.JSONField(default=dict, blank=True, verbose_name='بيانات الجاكيت الخاصة بالطالب')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الانضمام')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ آخر تعديل')

    class Meta:
        verbose_name = 'مقعد جاكيت في الدفعة'
        verbose_name_plural = 'مقاعد جاكيتات الدفعة'
        ordering = ['position', 'id']

    def __str__(self):
        return f"مقعد #{self.position}: {self.student_name} ({self.size}) - {self.group.title}"

    @property
    def is_customized(self):
        return self.is_confirmed

    @property
    def student_name_on_back(self):
        return (self.slot_config or {}).get('back', {}).get('name', {}).get('text', '')

    @property
    def notes(self):
        return (self.slot_config or {}).get('finishing', {}).get('notes', '')


