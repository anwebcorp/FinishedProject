from rest_framework import generics, permissions
from .models import PaymentMonth , PaidTillJoining, MonthlyPaidAddition
from .serializers import PaymentMonthSerializer ,  PaidTillJoiningSerializer, MonthlyPaidAdditionSerializer
from profilepage.models import Profile
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets



class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.meathod in permissions.SAFE_METHODS


class PaymentMonthListCreateView(generics.ListCreateAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        profile = Profile.objects.get(user=self.request.user)
        return PaymentMonth.objects.filter(profile=profile)
    

    
class PaidTillJoiningCreateView(generics.CreateAPIView):
    queryset = PaidTillJoining.objects.all()
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAdminUser]

# 👇 Employees can view their total paid amount
class TotalPaidView(generics.RetrieveAPIView):
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile = Profile.objects.get(user=self.request.user)
        return PaidTillJoining.objects.get(profile=profile)

# 👇 2. Admin can add monthly payments
class MonthlyPaidAddView(generics.ListCreateAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return MonthlyPaidAddition.objects.all()

# 👇 3. Employees can view their monthly payments
class EmployeeMonthlyPaymentsView(generics.ListAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        profile = Profile.objects.get(user=self.request.user)
        return MonthlyPaidAddition.objects.filter(profile=profile)

# 👇 4. Admin can set initial paid till joining amount for a profile (One-time only)
class AdminSetInitialPaidView(generics.CreateAPIView):
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        profile_id = request.data.get('profile')

        if PaidTillJoining.objects.filter(profile_id=profile_id).exists():
            return Response(
                {"profile": ["paid till joining with this profile already exists."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().create(request, *args, **kwargs)
