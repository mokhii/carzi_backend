from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ['id']
    list_display = ['email', 'full_name', 'is_active', 'is_staff', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'is_superuser']

    # فیلدهای بخش نمایش/ویرایش کاربر
    fieldsets = (
        (_('اطلاعات کاربری'), {
            'fields': ('email', 'password')
        }),
        (_('اطلاعات شخصی'), {
            'fields': ('full_name', 'phone')
        }),
        (_('سطوح دسترسی'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        (_('تاریخ‌ها'), {
            'fields': ('last_login', 'date_joined')
        }),
    )

    # فیلدهایی که در هنگام ایجاد کاربر در admin نمایش داده می‌شوند
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )

    search_fields = ['email', 'full_name', 'phone']
    readonly_fields = ['last_login', 'date_joined']
