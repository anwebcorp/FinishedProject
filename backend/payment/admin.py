from django.contrib import admin
from .models import PaymentMonth, Deduction, Allowance


# Inline for Deductions
class DeductionInline(admin.TabularInline):
    model = Deduction
    extra = 1


# Inline for Allowances
class AllowanceInline(admin.TabularInline):
    model = Allowance
    extra = 1


@admin.register(PaymentMonth)
class PaymentMonthAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'profile',
        'display_months',
        'basic_salary',
        'total_deductions',
        'total_allowances',
        'net_pay',
    )
    inlines = [DeductionInline, AllowanceInline]
    search_fields = ('profile__name',)

    def display_months(self, obj):
        return ", ".join(obj.months)
    display_months.short_description = "Months"


@admin.register(Deduction)
class DeductionAdmin(admin.ModelAdmin):
    list_display = ('reason', 'amount', 'payment_month')


@admin.register(Allowance)
class AllowanceAdmin(admin.ModelAdmin):
    list_display = ('name', 'amount', 'payment_month')
