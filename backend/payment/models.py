from django.db import models
from profilepage.models import Profile


class PaymentMonth(models.Model):
    STATUS_CHOICES = [
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
    ]

    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='salary_slips',
        null=True

    )

    # 👇 multiple months store honge
    months = models.JSONField(default=list)
    total_months = models.PositiveIntegerField(default=1)

    basic_salary = models.PositiveIntegerField(default=0)

    total_deductions = models.PositiveIntegerField(default=0)
    total_allowances = models.PositiveIntegerField(default=0)
    net_pay = models.PositiveIntegerField(default=0)

    payment_status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='unpaid'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # auto basic salary
        if self.profile and self.basic_salary == 0:
            self.basic_salary = self.profile.basic_salary

        # totals
        if self.pk:
            self.total_deductions = sum(d.amount for d in self.deductions.all())
            self.total_allowances = sum(a.amount for a in self.allowances.all())

        # 👇 salary = months * basic
        gross_salary = self.basic_salary * self.total_months
        self.net_pay = gross_salary - self.total_deductions + self.total_allowances

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.profile.name} ({self.months})"


class Deduction(models.Model):
    payment_month = models.ForeignKey(
        PaymentMonth,
        on_delete=models.CASCADE,
        related_name='deductions'
    )
    reason = models.CharField(max_length=255)
    amount = models.PositiveIntegerField(default=0)


class Allowance(models.Model):
    payment_month = models.ForeignKey(
        PaymentMonth,
        on_delete=models.CASCADE,
        related_name='allowances'
    )
    name = models.CharField(max_length=255)
    amount = models.PositiveIntegerField(default=0)
