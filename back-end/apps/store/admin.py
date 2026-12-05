from django.contrib import admin
from .models import Category, Product, ProductImage, ProductReview, SiteSetting, CustomerSuggestion, GalleryItem

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2

class ProductReviewInline(admin.TabularInline):
    model = ProductReview
    extra = 0

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'sort_order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('sort_order', 'is_active')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_price', 'is_customizable', 'is_featured', 'is_published', 'sort_order')
    list_filter = ('category', 'is_customizable', 'is_featured', 'is_published')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('base_price', 'is_featured', 'is_published', 'sort_order')
    inlines = [ProductImageInline, ProductReviewInline]

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'product', 'rating', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved', 'created_at')
    list_editable = ('is_approved',)
    search_fields = ('author_name', 'comment', 'product__name')

@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'description')
    search_fields = ('key', 'value', 'description')


@admin.register(CustomerSuggestion)
class CustomerSuggestionAdmin(admin.ModelAdmin):
    list_display = ('name', 'topic', 'is_reviewed', 'created_at')
    list_filter = ('topic', 'is_reviewed', 'created_at')
    search_fields = ('name', 'message')


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'sort_order', 'is_active', 'created_at')
    list_filter = ('is_active',)
    list_editable = ('sort_order', 'is_active')

