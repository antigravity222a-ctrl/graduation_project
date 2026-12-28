from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.dashboard.image_utils import convert_field_to_webp

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='المستخدم')
    phone = models.CharField(max_length=20, blank=True, verbose_name='رقم الجوال')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='الصورة الشخصية')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ التسجيل')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'الملف الشخصي'
        verbose_name_plural = 'الملفات الشخصية'

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.avatar, max_dim=800, quality=82, default_stem='avatar')
        super().save(*args, **kwargs)


class NationalAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses', verbose_name='العميل')
    full_name = models.CharField(max_length=150, verbose_name='الاسم الكامل للمستلم')
    phone = models.CharField(max_length=20, verbose_name='رقم جوال المستلم')
    country = models.CharField(max_length=50, default='المملكة العربية السعودية', verbose_name='الدولة')
    city = models.CharField(max_length=100, verbose_name='المدينة')
    district = models.CharField(max_length=100, verbose_name='الحي')
    street = models.CharField(max_length=150, verbose_name='اسم الشارع')
    national_address = models.CharField(max_length=20, blank=True, verbose_name='العنوان الوطني المختصر (مثال: RMBB2839)')
    details = models.TextField(blank=True, verbose_name='تفاصيل إضافية / المعالم القريبة')
    is_default = models.BooleanField(default=False, verbose_name='العنوان الافتراضي')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإضافة')

    class Meta:
        verbose_name = 'العنوان الوطني'
        verbose_name_plural = 'دفتر العناوين الوطنية'
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.city} ({self.district})"

    def save(self, *args, **kwargs):
        if self.is_default:
            NationalAddress.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class StaffAccount(models.Model):
    ROLE_CHOICES = [
        ('admin', 'مدير النظام الكامل'),
        ('reviewer', 'مدقق المدفوعات والطلبات'),
        ('designer', 'فريق التصميم والتطريز'),
        ('production', 'فريق الإنتاج والتجهيز'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_account', verbose_name='المستخدم')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='reviewer', verbose_name='الدور الإداري')
    active = models.BooleanField(default=True, verbose_name='نشط')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name='تاريخ التعطيل')

    class Meta:
        verbose_name = 'حساب موظف'
        verbose_name_plural = 'حسابات فريق العمل والإشراف'

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()

