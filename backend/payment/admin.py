from django.contrib import admin
from .models import PaymentMonth, AdvancePayment , PaidTillJoining, MonthlyPaidAddition


class AdvancePaymentInline(admin.TabularInline):  # you can also use StackedInline
    model = AdvancePayment
    extra = 1  

class PaymentMonthAdmin(admin.ModelAdmin):
    list_display = ('id' , 'profile', 'month', 'basic_salary', 'net_pay', 'status')
    inlines = [AdvancePaymentInline]


admin.site.register(PaymentMonth, PaymentMonthAdmin)
admin.site.register(AdvancePayment) 

