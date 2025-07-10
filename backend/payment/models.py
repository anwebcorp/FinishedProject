from django.db import models
from profilepage.models import Profile

class PaymentMonth(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='payment_months')
    month = models.CharField(max_length=50)
    base_salary = models.DecimalField(max_digits=10, decimal_places=2)
    final_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=[('Paid', 'Paid'), ('Unpaid', 'Unpaid')], default='Unpaid')
    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_final_payment(self):
        advances = self.advances.all()
        total_advance = sum(a.amount for a in advances)
        return self.base_salary - total_advance

    def save(self, *args, **kwargs):
        if not self.pk:
            super().save(*args, **kwargs)  # pehle save taake pk generate ho
        self.final_payment = self.calculate_final_payment()
        super().save(update_fields=['final_payment'])  # sirf final_payment update

    def __str__(self):
        return f"{self.profile.name} - {self.month}"



class AdvancePayment(models.Model):
    payment_month = models.ForeignKey(PaymentMonth, on_delete=models.CASCADE, related_name='advances')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.CharField(max_length=255, blank=True)
    given_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Advance {self.amount} for {self.payment_month}"
