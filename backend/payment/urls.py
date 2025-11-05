# urls.py
from django.urls import path
from .views import (
    PaymentMonthListCreateView,
    PaymentMonthDetailView,
    MySalarySlipsView,
    DownloadSalarySlipView
)

urlpatterns = [
    # Admin routes
    # Salary slip list + create (sirf admin create kar sakta hai)
    path('admin/salary-slips/', PaymentMonthListCreateView.as_view(), name='salary-slip-list-create'),

    # Salary slip detail (retrieve / update / delete by pk)
    path('admin/salary-slips/<int:pk>/', PaymentMonthDetailView.as_view(), name='salary-slip-detail'),

    # Employee route
    # Current employee apne slips dekh sakta hai
    path('my-salary-slips/', MySalarySlipsView.as_view(), name='my-salary-slips'),

    path('salary-slip/<int:pk>/download/', DownloadSalarySlipView.as_view(), name='download-salary-slip'),

]



"""
from loans.models import LoanSummary
from profilepage.models import Profile

profile = Profile.objects.get(name="Muhammad Mubeen")  # ya jo employee hai
LoanSummary.objects.filter(profile=profile)
"""