from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'branch', 'is_staff')
    list_filter = ('role', 'branch', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Be-Nice POS Role & Branch', {'fields': ('role', 'branch', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Be-Nice POS Role & Branch', {'fields': ('role', 'branch', 'phone')}),
    )