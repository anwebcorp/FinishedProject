# urls.py
from django.urls import path
from .views import (
    PaymentMonthListCreateView,
    PaymentMonthDetailView,
    MySalarySlipsView,
)

urlpatterns = [
    # admin can create salary slip, post .. 
    path('admin/salary-slips/', PaymentMonthListCreateView.as_view(), name='salary-slip-create-list'),
    #retrive by pk , delete, update
    path('admin/salary-slips/<int:pk>/', PaymentMonthDetailView.as_view(), name='salary-slip-detail'),

    # User route
    #employee can see their own data by get
    path('my-salary-slips/', MySalarySlipsView.as_view(), name='my-salary-slips'),



    #total paid section apis
    #admin can add initial pay, joining date throug post
    #path('admin/set-initial/', PaidTillJoiningCreateView.as_view(), name='set-initial'),
    #admin can add monthly additions, through post
   # path('admin/add-monthly/', MonthlyPaidAddView.as_view(), name='add-monthly'),

    # Employee APIs
    #employee will see their own date through get , it will return both paid and monthly.
   # path('my-total-paid/', TotalPaidView.as_view(), name='total-paid'),
    #it is not neccasry but someone want to see their monthly additions only
    #path('my-monthly-payments/', EmployeeMonthlyPaymentsView.as_view(), name='monthly-payments'),
]

