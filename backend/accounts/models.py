from django.db import models
from django.contrib.auth.models import User

class MonthlySheet(models.Model):
    month = models.IntegerField()
    year = models.IntegerField()
    is_approved = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_sheets')

    class Meta:
        unique_together = ('month', 'year')
        verbose_name_plural = "Monthly Sheets"

    def __str__(self):
        return f"Sheet for {self.month}/{self.year}"

    @property
    def total_monthly_expense(self):
        return sum(sub_head.total_sub_expense for sub_head in self.sub_heads_in_sheet.all())

class ExpenseHead(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_heads')

    def __str__(self):
        return self.name

    def total_for_sheet(self, monthly_sheet):
        sub_heads = self.sub_heads.filter(monthly_sheet=monthly_sheet)
        return sum(sh.total_sub_expense for sh in sub_heads)

class SubExpenseHead(models.Model):
    expense_head = models.ForeignKey(ExpenseHead, on_delete=models.CASCADE, related_name='sub_heads')
    monthly_sheet = models.ForeignKey(MonthlySheet, on_delete=models.CASCADE, related_name='sub_heads_in_sheet')
    name = models.CharField(max_length=255)

    class Meta:
        unique_together = ('monthly_sheet', 'name')
        verbose_name_plural = "Sub Expense Heads"

    def __str__(self):
        return f"{self.expense_head.name} - {self.name}"

    @property
    def total_sub_expense(self):
        return sum(item.amount for item in self.items.all())

class ExpenseItem(models.Model):
    sub_expense_head = models.ForeignKey(SubExpenseHead, on_delete=models.CASCADE, related_name='items')
    date = models.DateField()
    expense_type = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_by = models.CharField(max_length=255)
    paid_at = models.CharField(max_length=255)
    approved_by = models.CharField(max_length=255)
    bill_image = models.ImageField(upload_to='bills/', blank=True, null=True)

    def __str__(self):
        return f"{self.expense_type} on {self.date}"