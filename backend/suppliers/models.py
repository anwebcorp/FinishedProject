# suppliers/models.py
from django.db import models
# Sahi import: `Supplier` model ko `profilepage` app se import karein
from profilepage.models import Supplier 
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from decimal import Decimal
from django.db.models import Sum

# Payment Material Details Model
class PaymentMaterialDetails(models.Model):
    STATUS_CHOICES = (
        ('Unpaid', 'Unpaid'),
        ('Partially Paid', 'Partially Paid'),
        ('Paid', 'Paid'),
    )

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='material_details')
    material_name = models.CharField(max_length=100)
    total_quantity = models.FloatField()
    rate_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    remaining_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    note = models.TextField() 
    bill_image = models.ImageField(upload_to='bills/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Unpaid')
    created_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.material_name} for {self.supplier.name}"

# Payment Transaction Model
class PaymentTransaction(models.Model):
    payment_detail = models.ForeignKey(PaymentMaterialDetails, on_delete=models.CASCADE, related_name='transactions')
    paid_by_company = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True)
    receipt_image = models.ImageField(upload_to='receipts/', blank=True, null=True)
    paid_on = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Payment of {self.paid_by_company} for {self.payment_detail.material_name}"

# Auto-calculation ke liye signals
@receiver(pre_save, sender=PaymentMaterialDetails)
def calculate_amounts(sender, instance, **kwargs):
    if not instance.pk:
        quantity_decimal = Decimal(str(instance.total_quantity))
        instance.total_amount = quantity_decimal * instance.rate_per_unit
        instance.remaining_amount = instance.total_amount
        instance.paid_amount = 0

@receiver(post_save, sender=PaymentTransaction)
def update_payment_detail_amounts(sender, instance, **kwargs):
    payment_detail = instance.payment_detail
    
    total_paid = payment_detail.transactions.aggregate(Sum('paid_by_company'))['paid_by_company__sum'] or Decimal('0.00')

    payment_detail.paid_amount = total_paid
    payment_detail.remaining_amount = payment_detail.total_amount - total_paid

    if payment_detail.remaining_amount <= 0:
        payment_detail.status = 'Paid'
    elif total_paid > 0:
        payment_detail.status = 'Partially Paid'
    else:
        payment_detail.status = 'Unpaid'
    
    payment_detail.save(update_fields=['paid_amount', 'remaining_amount', 'status'])