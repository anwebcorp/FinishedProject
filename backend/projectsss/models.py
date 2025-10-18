from django.db import models
from django.utils import timezone
from django.db.models import Q


class Project(models.Model):
    name = models.CharField(max_length=200)

    def _str_(self):
        return self.name


class Head(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="heads" , null=True , blank=True)
    name = models.CharField(max_length=200)

    type = models.CharField(
        max_length=50,
        choices=[
            ("daily_expense", "Daily Expense"),
            ("supplier", "Supplier"),
            ("finance", "Financial Status"),
        ],
        default="daily_expense"
    )

    def _str_(self):
        return f"{self.name} ({self.type})"


class DailyExpense(models.Model):
    head = models.ForeignKey(Head, on_delete=models.CASCADE, related_name="daily_expenses" , null=True , blank=True)
    title = models.CharField(max_length=255)

    def _str_(self):
        return self.title


class MonthlyExpense(models.Model):
    daily_expense = models.ForeignKey(
        'DailyExpense', 
        on_delete=models.CASCADE, 
        related_name='months' , null=True , blank=True
    )
    title = models.CharField(max_length=255)

    def _str_(self):
        return self.title
    


class Category(models.Model):
    month = models.ForeignKey(
        'MonthlyExpense', 
        on_delete=models.CASCADE, 
        related_name='categories' , null=True , blank=True
    )
    title = models.CharField(max_length=255)

    def _str_(self):
        return self.title



class SubCategory(models.Model):
    category = models.ForeignKey(
        'Category', 
        on_delete=models.CASCADE, 
        related_name='subcategories' , null=True , blank=True
    )
    title = models.CharField(max_length=255)

    def _str_(self):
        return self.title


#Staff model hata diya
class Bill(models.Model):
    # TODO:These fields should be made non-nullable after proper data migration
    month = models.ForeignKey(
        MonthlyExpense, 
        on_delete=models.CASCADE, 
        related_name="month_bills",
        null=True,  # Keeping nullable for now
        blank=True
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name="catagory_bills",
        null=True,  # Keeping nullable for now
        blank=True
    )
    subcategory = models.ForeignKey(
        SubCategory, 
        on_delete=models.CASCADE, 
        related_name="sub_bills",
        null=True,  # Keeping nullable for now
        blank=True
    )

    voucher_no = models.CharField(max_length=50)
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=1000)
    approved_by = models.CharField(max_length=255)
    bill_image = models.ImageField(upload_to="bills/", null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["voucher_no"],
                condition=Q(date__year=timezone.now().year),
                name="unique_voucher_per_year"
            )
        ]

    def _str_(self):
        return f"Voucher {self.voucher_no} - {self.date}"
    

class BillImage(models.Model):
    bill = models.ForeignKey(Bill , on_delete=models.CASCADE , related_name='images')
    image = models.ImageField(upload_to="bills/")

    def __str__(self):
        return f"Image for Bill {self.bill.voucher_no}"    



class FinancialStatus(models.Model):
    head = models.ForeignKey(
        Head, 
        on_delete=models.CASCADE, 
        related_name="financial_status" , null=True , blank=True
    )
    name = models.CharField(max_length=255)  # jisne payment di
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    PAYMENT_SOURCE_CHOICES = [
        ("owner", "Owner"),
        ("partner", "Partner"),
        ("department", "Department"),
    ]
    source = models.CharField(max_length=20, choices=PAYMENT_SOURCE_CHOICES)

    def _str_(self):
        return f"{self.name} - {self.amount} ({self.source})"



class Supplier(models.Model):
    head = models.ForeignKey("Head", on_delete=models.CASCADE, related_name="suppliers")
    name = models.CharField(max_length=200)

    def _str_(self):
        return self.name


# Company → Supplier Payment
class SupplierPayment(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="payments" , default=1)
    project = models.ForeignKey("Project", on_delete=models.CASCADE, related_name="supplier_payments" , default=1)
    voucher_no = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField(blank=True, null=True)
    bill_image = models.ImageField(upload_to="supplier_payments/", blank=True, null=True)

    def _str_(self):
        return f"Payment {self.voucher_no} - {self.supplier.name}"


# Supplier → Company Bill
class SupplierBill(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="bills")
    project = models.ForeignKey("Project", on_delete=models.CASCADE, related_name="supplier_bills")
    bill_no = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField(blank=True, null=True)
    bill_image = models.ImageField(upload_to="supplier_bills/", blank=True, null=True)

    def _str_(self):
        return f"Bill {self.bill_no} - {self.supplier.name}"