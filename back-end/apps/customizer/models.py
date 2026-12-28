from django.db import models
from django.contrib.auth.models import User

from apps.dashboard.image_utils import convert_field_to_webp

class PricingConfig(models.Model):
    key = models.CharField(max_length=50, primary_key=True, verbose_name='معرّف البند')
    value = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='السعر / الخصم (ر.س)')
    description = models.CharField(max_length=200, verbose_name='الوصف والشروط')

    class Meta:
        verbose_name = 'بند تسعير الجاكيت'
        verbose_name_plural = 'مصفوفة إعدادات التسعير الحي (Pricing Matrix)'

    def __str__(self):
        return f"{self.description} ({self.key}): {self.value:g} ر.س"


class JacketColor(models.Model):
    MATERIAL_CHOICES = [
        ('cotton', 'خامة القطن'),
        ('leather', 'خامة الجلد'),
    ]
    material = models.CharField(max_length=20, choices=MATERIAL_CHOICES, default='cotton', verbose_name='نوع الخامة')
    name = models.CharField(max_length=50, verbose_name='اسم اللون')
    hex = models.CharField(max_length=10, verbose_name='رمز اللون (HEX Code)')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='ترتيب العرض')
    is_active = models.BooleanField(default=True, verbose_name='متاح في المخصص')

    class Meta:
        verbose_name = 'لون خامة'
        verbose_name_plural = 'ألوان أقمشة وجلود الجاكيت'
        ordering = ['material', 'sort_order', 'id']

    def __str__(self):
        return f"{self.name} ({self.get_material_display()}) - {self.hex}"


class RibbingPattern(models.Model):
    name = models.CharField(max_length=100, verbose_name='اسم نمط المطاط')
    collar_hex = models.CharField(max_length=10, default='#1a1a1a', verbose_name='لون أرضية الياقة')
    cuffs_hex = models.CharField(max_length=10, default='#1a1a1a', verbose_name='لون أرضية الأساور')
    accent_hex = models.CharField(max_length=10, default='#ffffff', verbose_name='لون الخط المقلم')
    preview_image = models.ImageField(upload_to='ribbings/', blank=True, null=True, verbose_name='صورة المعاينة')
    is_active = models.BooleanField(default=True, verbose_name='متاح')

    class Meta:
        verbose_name = 'نمط أساور ومطاط'
        verbose_name_plural = 'أنماط خطوط الياقة والأساور (Ribbing)'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.preview_image, max_dim=800, quality=82, default_stem='ribbing')
        super().save(*args, **kwargs)


class JacketFont(models.Model):
    name = models.CharField(max_length=50, verbose_name='اسم الخط')
    font_family = models.CharField(max_length=100, verbose_name='اسم عائلة الخط في CSS')
    font_file = models.FileField(upload_to='fonts/', blank=True, null=True, verbose_name='ملف الخط (woff2/ttf)')
    is_arabic = models.BooleanField(default=False, verbose_name='خط عربي')
    is_active = models.BooleanField(default=True, verbose_name='متاح للتطريز')

    class Meta:
        verbose_name = 'خط تطريز'
        verbose_name_plural = 'خطوط تطريز الأسماء (Embroidery Fonts)'

    def __str__(self):
        return f"{self.name} ({'عربي' if self.is_arabic else 'إنجليزي'})"


class PatchLibrary(models.Model):
    CATEGORY_CHOICES = [
        ('letters', 'حروف جامعية مطرزة (Chenille Letters)'),
        ('senior_years', 'سنوات التخرج (Senior 26, Class of 26...)'),
        ('symbols', 'رموز ونجوم وزهور'),
        ('crests', 'شعارات جامعية ومؤسسية'),
    ]
    name = models.CharField(max_length=100, verbose_name='اسم الباتش')
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='symbols', verbose_name='الفئة')
    image = models.ImageField(upload_to='patches/library/', verbose_name='ملف الباتش (PNG/SVG شفاف)')
    is_active = models.BooleanField(default=True, verbose_name='متاح في المكتبة')

    class Meta:
        verbose_name = 'باتش من المكتبة'
        verbose_name_plural = 'مكتبة باتشات وحروف التطريز (Patch Library)'

    def __str__(self):
        return f"{self.name} [{self.get_category_display()}]"

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.image, max_dim=1000, quality=85, default_stem='patch')
        super().save(*args, **kwargs)


class JacketDraft(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jacket_drafts', verbose_name='العميل')
    name = models.CharField(max_length=150, default='تصميم جاكيت جديد', verbose_name='اسم التصميم المسودة')
    config = models.JSONField(verbose_name='بيانات التخصيص الكاملة (JSON State)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الحفظ')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ آخر تعديل')

    class Meta:
        verbose_name = 'مسودة تصميم جاكيت'
        verbose_name_plural = 'مسودات تصاميم الجاكيتات'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.name} - {self.user.username}"


class CustomUpload(models.Model):
    UPLOAD_TYPES = [
        ('chest_logo', 'شعار الصدر'),
        ('back_logo', 'شعار الظهر'),
        ('sleeve_patch', 'باتش مخصص للكم'),
        ('idea', 'صورة فكرة توضيحية'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='المستخدم')
    upload_type = models.CharField(max_length=30, choices=UPLOAD_TYPES, default='sleeve_patch', verbose_name='نوع المرفق')
    file = models.FileField(upload_to='customizer_uploads/%Y/%m/', verbose_name='الملف المرفوع')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الرفع')

    class Meta:
        verbose_name = 'مرفق مخصص'
        verbose_name_plural = 'مرفوعات التطريز والتصاميم المخصصة'

    def __str__(self):
        return f"{self.get_upload_type_display()} - {self.file.name}"

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.file, max_dim=1200, quality=84, default_stem='custom-upload')
        super().save(*args, **kwargs)

