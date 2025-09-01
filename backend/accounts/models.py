from django.db import models
from django.contrib.auth.models import User

# Har mahine ki expense sheet
class MonthlySheet(models.Model):
    month = models.IntegerField()
    year = models.IntegerField()
    total_monthly_expense = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00
    )
    is_approved = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_sheets')
    
    class Meta:
        unique_together = ('month', 'year')
        verbose_name_plural = "Monthly Sheets"

    def __str__(self):
        return f"Sheet for {self.month}/{self.year}"

# Main expense category, jaise 'Petroleum Expense'
class ExpenseHead(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_heads')

    def __str__(self):
        return self.name

# Sub-category, jaise 'car petrolium expense'. Iska apna manual total hoga.
class SubExpenseHead(models.Model):
    expense_head = models.ForeignKey(ExpenseHead, on_delete=models.CASCADE, related_name='sub_heads')
    monthly_sheet = models.ForeignKey(MonthlySheet, on_delete=models.CASCADE, related_name='sub_heads_in_sheet')
    name = models.CharField(max_length=255)
    total_sub_expense = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00
    )
    
    class Meta:
        unique_together = ('monthly_sheet', 'name')
        verbose_name_plural = "Sub Expense Heads"

    def __str__(self):
        return f"{self.expense_head.name} - {self.name}"

# Har ek individual kharch ki entry
class ExpenseItem(models.Model):
    sub_expense_head = models.ForeignKey(SubExpenseHead, on_delete=models.CASCADE, related_name='items')
    date = models.DateField()
    expense_type = models.CharField(max_length=255) # Jaise 'petrol', 'repair', etc.
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    purchased_by = models.CharField(max_length=255)
    paid_at = models.CharField(max_length=255)
    approved_by = models.CharField(max_length=255)
    bill_image = models.ImageField(upload_to='bills/', blank=True, null=True) 
    
    def __str__(self):
        return f"{self.expense_type} on {self.date}"
