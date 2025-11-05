from django.contrib import admin
from .models import Loan, LoanRepayment, LoanSummary


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('id' , 'profile', 'issue_date', 'reason', 'amount')
    list_filter = ('issue_date',)
    search_fields = ('profile__name', 'reason')
    ordering = ('-issue_date',)


@admin.register(LoanRepayment)
class LoanRepaymentAdmin(admin.ModelAdmin):
    list_display = ('profile', 'repay_date', 'reason', 'amount')
    list_filter = ('repay_date',)
    search_fields = ('profile__name', 'reason')
    ordering = ('-repay_date',)


@admin.register(LoanSummary)
class LoanSummaryAdmin(admin.ModelAdmin):
    list_display = ('profile', 'total_loan', 'total_repaid', 'remaining')
    search_fields = ('profile__name',)
    readonly_fields = ('remaining',)
