from django.urls import path
from .views import (
    LoanListCreateView,
    LoanRepaymentListCreateView,
    LoanSummaryDetailView
)

urlpatterns = [
    path('loans/', LoanListCreateView.as_view(), name='loan-list-create'),
    path('repayments/', LoanRepaymentListCreateView.as_view(), name='repayment-list-create'),
    path('summary/<int:pk>/', LoanSummaryDetailView.as_view(), name='loan-summary-detail'),
]
