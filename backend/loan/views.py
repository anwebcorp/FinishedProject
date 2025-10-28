from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from .models import Loan, LoanRepayment, LoanSummary
from .serializers import LoanSerializer, LoanRepaymentSerializer, LoanSummarySerializer
from profilepage.models import Profile


class LoanCreateView(generics.CreateAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer

    def perform_create(self, serializer):
        loan = serializer.save()
        summary, created = LoanSummary.objects.get_or_create(profile=loan.profile)
        summary.total_loan += loan.amount
        summary.save()


class LoanRepayView(generics.CreateAPIView):
    queryset = LoanRepayment.objects.all()
    serializer_class = LoanRepaymentSerializer

    def perform_create(self, serializer):
        repayment = serializer.save()
        summary, created = LoanSummary.objects.get_or_create(profile=repayment.profile)
        summary.total_repaid += repayment.amount
        summary.save()


class LoanSummaryView(generics.RetrieveAPIView):
    queryset = LoanSummary.objects.all()
    serializer_class = LoanSummarySerializer
    lookup_field = 'profile_id'  # Example: /api/loan-summary/3/
