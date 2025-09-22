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
    
]

