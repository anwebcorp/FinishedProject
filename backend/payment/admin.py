from django.contrib import admin
from .models import PaymentMonth, Deduction, Allowance


# Inline for Deductions
class DeductionInline(admin.TabularInline):   # use StackedInline if you want bigger form
    model = Deduction
    extra = 1


# Inline for Allowances
class AllowanceInline(admin.TabularInline):
    model = Allowance
    extra = 1


# PaymentMonth with deductions + allowances inline
class PaymentMonthAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'profile', 'month', 
        'basic_salary', 'total_deductions', 
        'total_allowances', 'net_pay'
    )
    inlines = [DeductionInline, AllowanceInline]
    list_filter = ('month', 'profile')
    search_fields = ('profile__name', 'month')


# Register all models
admin.site.register(PaymentMonth, PaymentMonthAdmin)
admin.site.register(Deduction)
admin.site.register(Allowance)

