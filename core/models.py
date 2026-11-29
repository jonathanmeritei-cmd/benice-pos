from django.db import models

class Branch(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=255)
    phone = models.CharField(max_length=20)
    till_or_paybill = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class BusinessConfig(models.Model):
    business_name = models.CharField(max_length=150, default="Be-Nice Computers")
    kra_pin = models.CharField(max_length=50, blank=True)
    receipt_header = models.TextField(blank=True)
    receipt_footer = models.TextField(default="Thank you for choosing Be-Nice Computers!")
    rate_per_minute_browsing = models.DecimalField(max_digits=8, decimal_places=2, default=2.00)

    def __str__(self):
        return self.business_name