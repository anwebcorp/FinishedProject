from django.db import models
from profilepage.models import Profile


class PaymentMonth(models.Model):
    STATUS_CHOICES = [
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='salary_slips', null=True, blank=True)
    month = models.CharField(max_length=50)  # Example: "January 2025"
    basic_salary = models.PositiveIntegerField(default=0)

    total_deductions = models.PositiveIntegerField(default=0)
    total_allowances = models.PositiveIntegerField(default=0)
    net_pay = models.PositiveIntegerField(default=0)

    # ✅ New Field
    payment_status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='unpaid'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.name} - {self.month} ({self.get_payment_status_display()})"

    def save(self, *args, **kwargs):
        # Calculate total deductions
        self.total_deductions = sum(d.amount for d in self.deductions.all()) if self.pk else 0
        # Calculate total allowances
        self.total_allowances = sum(a.amount for a in self.allowances.all()) if self.pk else 0
        # Net Pay = Basic - Deductions + Allowances
        self.net_pay = self.basic_salary - self.total_deductions + self.total_allowances
        super().save(*args, **kwargs)


class Deduction(models.Model):
    payment_month = models.ForeignKey(PaymentMonth, on_delete=models.CASCADE, related_name='deductions')
    reason = models.CharField(max_length=255)
    amount = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Deduction: {self.reason} - {self.amount}"


class Allowance(models.Model):
    payment_month = models.ForeignKey(PaymentMonth, on_delete=models.CASCADE, related_name='allowances')
    name = models.CharField(max_length=255)
    amount = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Allowance: {self.name} - {self.amount}"
