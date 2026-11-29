from django.contrib import admin
from .models import Branch, BusinessConfig

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'phone', 'till_or_paybill', 'is_active')

@admin.register(BusinessConfig)
class BusinessConfigAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'kra_pin', 'rate_per_minute_browsing')