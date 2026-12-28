from django.db import models
from django.urls import reverse

from apps.dashboard.image_utils import convert_field_to_webp

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='اسم الفئة')
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, verbose_name='الاسم اللطيف (Slug)')
    description = models.TextField(blank=True, verbose_name='الوصف')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='صورة الفئة الدائرية')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='ترتيب العرض')
    is_active = models.BooleanField(default=True, verbose_name='مفعلة')

    class Meta:
        verbose_name = 'فئة المنتجات'
        verbose_name_plural = 'فئات المنتجات'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:category_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.image, max_dim=800, quality=82, default_stem='category')
        super().save(*args, **kwargs)


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name='اسم المنتج')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='الاسم اللطيف (Slug)')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='الفئة')
    description = models.TextField(verbose_name='الوصف والخصائص')
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name='السعر الأساسي (0 = حسب الطلب)')
    is_customizable = models.BooleanField(default=False, verbose_name='قابل للتخصيص الكامل')
    is_featured = models.BooleanField(default=False, verbose_name='مميز في الصفحة الرئيسية')
    is_published = models.BooleanField(default=True, verbose_name='منشور')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='ترتيب العرض')
    
    # تفاصيل المقاسات والمعاينة
    size_chart_data = models.JSONField(blank=True, default=dict, verbose_name='بيانات جدول المقاسات (بالإنش)')
    care_instructions = models.JSONField(blank=True, default=list, verbose_name='إرشادات الغسيل والعناية')
    features = models.JSONField(blank=True, default=list, verbose_name='الميزات الرئيسية')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإضافة')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'المنتج'
        verbose_name_plural = 'المنتجات'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:product_detail', kwargs={'slug': self.slug})

    @property
    def main_image(self):
        img = self.images.filter(is_main=True).first()
        if not img:
            img = self.images.first()
        return img.image if img else None

    @property
    def price_display(self):
        if self.base_price > 0:
            return f"{self.base_price:g} ر.س"
        return "السعر حسب الطلب"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='المنتج')
    image = models.ImageField(upload_to='products/', verbose_name='الصورة')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='النص البديل')
    is_main = models.BooleanField(default=False, verbose_name='الصورة الرئيسية')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='ترتيب العرض')

    class Meta:
        verbose_name = 'صورة المنتج'
        verbose_name_plural = 'معرض صور المنتجات'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"صورة لـ {self.product.name}"

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.image, max_dim=1200, quality=82, default_stem='product')
        super().save(*args, **kwargs)


class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='المنتج')
    author_name = models.CharField(max_length=100, verbose_name='اسم العميلة')
    rating = models.PositiveSmallIntegerField(choices=[(i, f"{i} نجوم") for i in range(1, 6)], default=5, verbose_name='التقييم')
    comment = models.TextField(verbose_name='التعليق والتجربة')
    is_approved = models.BooleanField(default=True, verbose_name='معتمد للنشر')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإرسال')

    class Meta:
        verbose_name = 'تقييم العميل'
        verbose_name_plural = 'تقييمات المنتجات'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} ({self.rating}★) - {self.product.name}"


class SiteSetting(models.Model):
    key = models.CharField(max_length=100, primary_key=True, verbose_name='المفتاح')
    value = models.TextField(verbose_name='القيمة')
    description = models.CharField(max_length=255, blank=True, verbose_name='الوصف')

    class Meta:
        verbose_name = 'إعداد للمتجر'
        verbose_name_plural = 'إعدادات الموقع والمتجر'

    def __str__(self):
        return f"{self.key}: {self.value[:30]}"


class CustomerSuggestion(models.Model):
    name = models.CharField(max_length=120, blank=True, verbose_name='الاسم')
    topic = models.CharField(max_length=100, default='أخرى', verbose_name='مجال الاقتراح')
    message = models.TextField(verbose_name='نص الاقتراح')
    is_reviewed = models.BooleanField(default=False, verbose_name='تمت المراجعة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإرسال')

    class Meta:
        verbose_name = 'اقتراح عميل'
        verbose_name_plural = 'اقتراحات العملاء'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name or 'زائرة'} ({self.topic})"


class GalleryItem(models.Model):
    title = models.CharField(max_length=150, verbose_name='عنوان التصميم')
    image = models.ImageField(upload_to='gallery/', verbose_name='الصورة')
    sort_order = models.PositiveIntegerField(default=0, verbose_name='ترتيب العرض')
    is_active = models.BooleanField(default=True, verbose_name='مفعل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإضافة')

    class Meta:
        verbose_name = 'صورة معرض'
        verbose_name_plural = 'معرض الأعمال (Gallery)'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        convert_field_to_webp(self.image, max_dim=1400, quality=82, default_stem='gallery')
        super().save(*args, **kwargs)

