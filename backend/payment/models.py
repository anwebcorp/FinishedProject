from django.db import models
from profilepage.models import Profile
from django.db import models
from profilepage.models import Profile


class PaymentMonth(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='payment_months' , null=True , blank=True)
    month = models.CharField(max_length=50)
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)

class PaymentMonth(models.Model):
    STATUS_CHOICES = (
        ('Paid', 'Paid'),
        ('Unpaid', 'Unpaid')
    )

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='salary_slips' , null=True , blank=True)
    month = models.CharField(max_length=50)
    basic_salary = models.PositiveIntegerField(default=0)

    leave_deduction = models.PositiveIntegerField(default=0)
    leave_deduction_message = models.TextField(blank=True)

    equipment_recovery = models.PositiveIntegerField(default=0)
    equipment_recovery_message = models.TextField(blank=True)

    loan_deduction = models.PositiveIntegerField(default=0)
    loan_deduction_message = models.TextField(blank=True)

    total_advance = models.PositiveIntegerField(default=0)
    net_pay = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Unpaid')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.name} - {self.month}"
    

    def save(self, *args, **kwargs):
        self.total_advance = sum(a.amount for a in self.advances.all()) if self.pk else 0
        self.net_pay = (
            self.basic_salary
            - self.leave_deduction
            - self.equipment_recovery
            - self.loan_deduction
            - self.total_advance
        )
        super().save(*args, **kwargs)




class AdvancePayment(models.Model):
    payment_month = models.ForeignKey(PaymentMonth, on_delete=models.CASCADE, related_name='advances')
    amount = models.PositiveIntegerField()
    note = models.CharField(max_length=255)
    given_on = models.DateField()

    def __str__(self):
        return f"{self.payment_month.profile.name} - {self.note} ({self.amount})"
    


class PaidTillJoining(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='total_paid')
    joining_date = models.DateField()
    initial_amount = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.profile.name} - Initial: ₹{self.initial_amount}"

class MonthlyPaidAddition(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='monthly_payments', null=True)
    month = models.CharField(max_length=20)  # Format: "January 2025"
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.name} - {self.month}: ₹{self.amount}"