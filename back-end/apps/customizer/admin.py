from django.contrib import admin
from .models import PricingConfig, JacketColor, RibbingPattern, JacketFont, PatchLibrary, JacketDraft, CustomUpload

@admin.register(PricingConfig)
class PricingConfigAdmin(admin.ModelAdmin):
    list_display = ('key', 'value', 'description')
    list_editable = ('value',)
    search_fields = ('key', 'description')

@admin.register(JacketColor)
class JacketColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'material', 'hex', 'sort_order', 'is_active')
    list_filter = ('material', 'is_active')
    list_editable = ('hex', 'sort_order', 'is_active')
    search_fields = ('name', 'hex')

@admin.register(RibbingPattern)
class RibbingPatternAdmin(admin.ModelAdmin):
    list_display = ('name', 'collar_hex', 'cuffs_hex', 'accent_hex', 'is_active')
    list_filter = ('is_active',)

@admin.register(JacketFont)
class JacketFontAdmin(admin.ModelAdmin):
    list_display = ('name', 'font_family', 'is_arabic', 'is_active')
    list_filter = ('is_arabic', 'is_active')

@admin.register(PatchLibrary)
class PatchLibraryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name',)

@admin.register(JacketDraft)
class JacketDraftAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at', 'updated_at')
    search_fields = ('name', 'user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(CustomUpload)
class CustomUploadAdmin(admin.ModelAdmin):
    list_display = ('file', 'user', 'upload_type', 'created_at')
    list_filter = ('upload_type', 'created_at')

