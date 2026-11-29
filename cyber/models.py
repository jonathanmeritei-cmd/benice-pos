from django.db import models
from django.conf import settings
from django.utils import timezone
from core.models import Branch

class CyberService(models.Model):
    class PricingModel(models.TextChoices):
        PER_PAGE = 'PER_PAGE', 'Per Page (Printing / Photocopy)'
        PER_MINUTE = 'PER_MINUTE', 'Per Minute (Browsing / Typing Timer)'
        FIXED = 'FIXED', 'Fixed Service Fee (e-Citizen / KRA / Binding)'

    name = models.CharField(max_length=150)
    pricing_model = models.CharField(max_length=15, choices=PricingModel.choices, default=PricingModel.PER_PAGE)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (KES {self.unit_price})"

class JobTicket(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        READY_FOR_PAYMENT = 'READY_FOR_PAYMENT', 'Ready for Payment'
        PAID = 'PAID', 'Paid'
        CANCELLED = 'CANCELLED', 'Cancelled'

    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='job_tickets')
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='cyber_jobs')
    customer_name = models.CharField(max_length=100, default="Walk-in Customer")
    customer_phone = models.CharField(max_length=20, blank=True)
    service = models.ForeignKey(CyberService, on_delete=models.PROTECT)
    station_number = models.CharField(max_length=20, blank=True, help_text="e.g. PC-01")
    
    # Timer fields for browsing / automatic typing
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    # Quantity (pages, minutes, or 1 for fixed service)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            timestamp = timezone.now().strftime('%y%m%d%H%M%S')
            self.ticket_number = f"JT-{timestamp}"
        if not self.unit_price and self.service:
            self.unit_price = self.service.unit_price
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_number} - {self.service.name} ({self.status})"