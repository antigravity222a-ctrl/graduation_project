from django.contrib import admin
from .models import GroupOrder, GroupOrderSlot

class GroupOrderSlotInline(admin.TabularInline):
    model = GroupOrderSlot
    extra = 0
    fields = ('position', 'student_name', 'student_phone', 'size', 'is_leader', 'is_confirmed')

@admin.register(GroupOrder)
class GroupOrderAdmin(admin.ModelAdmin):
    list_display = ('title', 'invite_code', 'leader', 'planned_count', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'invite_code', 'leader__username', 'leader__email')
    inlines = [GroupOrderSlotInline]

@admin.register(GroupOrderSlot)
class GroupOrderSlotAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'group', 'position', 'size', 'is_leader', 'is_confirmed')
    list_filter = ('size', 'is_leader', 'is_confirmed')
    search_fields = ('student_name', 'student_phone', 'group__title', 'group__invite_code')

