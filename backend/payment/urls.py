from django.urls import path
from .views import PaymentMonthView, AdvancePaymentView , UserPaymentHistoryView

urlpatterns = [
    # Get, Create, Update month records
    path('payments/<int:profile_id>/', PaymentMonthView.as_view(), name='payment-month'),

    # Add advance payment
    path('payments/advance/<int:month_id>/', AdvancePaymentView.as_view(), name='advance-payment'),
    path('my-payments/', UserPaymentHistoryView.as_view(), name='user_payments'),
]
