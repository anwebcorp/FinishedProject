from django.db import models
from django.utils import timezone
from django.db.models import Q

class Project(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Head(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="heads")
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

    def __str__(self):
        return f"{self.name} ({self.type})"


class DailyExpense(models.Model):
    head = models.ForeignKey(Head, on_delete=models.CASCADE, related_name="daily_expenses")
    title = models.CharField(max_length=255)

    def __str__(self):
        return self.title


class MonthlyExpense(models.Model):
    daily_expense = models.ForeignKey(
        'DailyExpense', 
        on_delete=models.CASCADE, 
        related_name='months'
    )
    title = models.CharField(max_length=255)

    def __str__(self):
        return self.title
    

#main heads from here



class Category(models.Model):
    month = models.ForeignKey(
        'MonthlyExpense', 
        on_delete=models.CASCADE, 
        related_name='categories'
    )
    title = models.CharField(max_length=255)

    def __str__(self):
        return self.title



class SubCategory(models.Model):
    category = models.ForeignKey(
        'Category', 
        on_delete=models.CASCADE, 
        related_name='subcategories'
    )
    title = models.CharField(max_length=255)

    def __str__(self):
        return self.title


class Staff(models.Model):
    subcategory = models.ForeignKey(
        'SubCategory',
        on_delete=models.CASCADE,
        related_name='staff_members'   
    )
    name = models.CharField(max_length=255)  

    def __str__(self):
        return self.name


class Bill(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='bills')
    voucher_no = models.CharField(max_length=50)
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_type = models.CharField(max_length=255)
    purchased_by = models.CharField(max_length=255)
    paid_at = models.CharField(max_length=255)
    approved_by = models.CharField(max_length=255)
    bill_image = models.ImageField(upload_to='bills/' , null=True , blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['voucher_no'],
                condition=Q(date__year=timezone.now().year),  # voucher unique per year
                name='unique_voucher_per_year'
            )
        ]

    def __str__(self):
        return f"Voucher {self.voucher_no} - {self.date}"
    



class FinancialStatus(models.Model):
    head = models.ForeignKey(
        Head, 
        on_delete=models.CASCADE, 
        related_name="financial_status"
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

    def __str__(self):
        return f"{self.name} - {self.amount} ({self.source})"
