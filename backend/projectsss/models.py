from django.db import models
from django.utils import timezone


class Project(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Head(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="heads")
    name = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.name} ({self.project.name})"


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
        unique_together = ('voucher_no', 'date')  # voucher unique per year can be enforced in serializer

    def __str__(self):
        return f"{self.voucher_no} - {self.staff.name}"
    