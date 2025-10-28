from django.db import models
from django.utils import timezone
from profilepage.models import Profile


class Loan(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='loans')
    issue_date = models.DateField(default=timezone.now)
    reason = models.CharField(max_length=200)
    amount = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.profile.name} - Loan {self.amount} ({self.issue_date})"


class LoanRepayment(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='repayments')
    repay_date = models.DateField(default=timezone.now)
    reason = models.CharField(max_length=200)
    amount = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.profile.name} - Repaid {self.amount} ({self.repay_date})"


class LoanSummary(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='loan_summary')
    total_loan = models.PositiveIntegerField(default=0)
    total_repaid = models.PositiveIntegerField(default=0)

    @property
    def remaining(self):
        return self.total_loan - self.total_repaid

    def __str__(self):
        return f"{self.profile.name} - Remaining: {self.remaining}"
