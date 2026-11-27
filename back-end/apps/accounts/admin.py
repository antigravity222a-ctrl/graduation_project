from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile, NationalAddress, StaffAccount

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'الملف الشخصي'

class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(NationalAddress)
class NationalAddressAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'city', 'district', 'phone', 'is_default', 'created_at')
    list_filter = ('city', 'is_default')
    search_fields = ('full_name', 'phone', 'national_address', 'city', 'district')

@admin.register(StaffAccount)
class StaffAccountAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'active', 'created_at')
    list_filter = ('role', 'active')
    search_fields = ('user__username', 'user__email')

