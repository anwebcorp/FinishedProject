from rest_framework import generics, permissions
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import PaymentMonth, Deduction, Allowance
from .serializers import PaymentMonthSerializer
from profilepage.models import Profile


# ✅ Custom Permission
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.method in permissions.SAFE_METHODS


# ✅ List all salary slips OR create new (Admin only can create)
class PaymentMonthListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = PaymentMonth.objects.all()
        profile_id = self.request.query_params.get('profile')

        if profile_id:
            try:
                profile = Profile.objects.get(id=profile_id)
                queryset = queryset.filter(profile=profile)
            except Profile.DoesNotExist:
                return PaymentMonth.objects.none()
        return queryset


# ✅ Retrieve / Update / Delete single salary slip
class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


# ✅ Employee apna salary slip khud dekh sakta hai
class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            profile = Profile.objects.get(user=self.request.user)
            return PaymentMonth.objects.filter(profile=profile)
        except Profile.DoesNotExist:
            return PaymentMonth.objects.none()

