from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import Branch

class User(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', 'Super Admin (Imara Tech)'
        OWNER = 'OWNER', 'Business Owner'
        MANAGER = 'MANAGER', 'Manager'
        CASHIER = 'CASHIER', 'Cashier'
        CYBER_OPERATOR = 'CYBER_OPERATOR', 'Cyber Operator'
        ACCOUNTANT = 'ACCOUNTANT', 'Accountant'
        STOCK_CONTROLLER = 'STOCK_CONTROLLER', 'Stock Controller'

    role = models.CharField(max_length=25, choices=Role.choices, default=Role.CASHIER)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff')
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"