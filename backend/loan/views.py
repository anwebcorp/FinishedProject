from rest_framework import generics, permissions
from .models import Loan, LoanRepayment, LoanSummary
from .serializers import LoanSerializer, LoanRepaymentSerializer, LoanSummarySerializer


# ✅ Admin can view/create; employee can only view their own
class LoanListCreateView(generics.ListCreateAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:  # Admin
            return Loan.objects.all()
        return Loan.objects.filter(profile__user=user)  # Employee can only see own loans

    def perform_create(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionError("Only admin can add loans.")
        serializer.save()


class LoanRepaymentListCreateView(generics.ListCreateAPIView):
    queryset = LoanRepayment.objects.all()
    serializer_class = LoanRepaymentSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return LoanRepayment.objects.all()
        return LoanRepayment.objects.filter(profile__user=user)

    def perform_create(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionError("Only admin can add repayments.")
        serializer.save()


class LoanSummaryDetailView(generics.RetrieveAPIView):
    queryset = LoanSummary.objects.all()
    serializer_class = LoanSummarySerializer

    def get_object(self):
        user = self.request.user
        if user.is_staff:
            return super().get_object()
        return LoanSummary.objects.get(profile__user=user)
