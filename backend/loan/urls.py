from django.urls import path
from .views import LoanCreateView, LoanRepayView, LoanSummaryView

urlpatterns = [
    path('add-loan/', LoanCreateView.as_view(), name='add-loan'),
    path('repay-loan/', LoanRepayView.as_view(), name='repay-loan'),
    path('loan-summary/<int:profile_id>/', LoanSummaryView.as_view(), name='loan-summary'),
]
