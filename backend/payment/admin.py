from django.contrib import admin
from .models import PaymentMonth , AdvancePayment



class AdvancePaymentInline(admin.TabularInline):
    model = AdvancePayment
    extra = 0

class PaymentMonthAdmin(admin.ModelAdmin):
    inlines = [AdvancePaymentInline]
    list_display = ['id' , 'profile' , 'month' , 'final_payment' , 'status']

admin.site.register(PaymentMonth, PaymentMonthAdmin)
admin.site.register(AdvancePayment)
